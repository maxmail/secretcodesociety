"""Local talking-avatar clips with InfiniteTalk in ComfyUI (free, runs on your own GPU).

Used by build_episode.py when the episode (or --avatar) says "local". It can also run alone:

    python tools/local_avatar.py handler.png narration.wav out.mp4

How it works
  * The narration is cut into overlapping 81-frame chunks (3.24 s at 25 fps).
  * Each chunk is one InfiniteTalk pass in ComfyUI. Every pass after the first starts from the
    last 9 frames of the pass before it, so head and body motion carry on smoothly.
  * The passes are joined, trimmed to the narration length and given the narration audio.

ComfyUI must be open (ComfyUI Desktop) with the InfiniteTalk models installed. Set COMFY_URL
in .env if it isn't on http://127.0.0.1:8188.
"""
import json
import math
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
import uuid
import wave

import numpy as np

FPS = 25            # InfiniteTalk works at 25 fps
LENGTH = 81         # frames per pass
MOTION = 9          # frames carried into the next pass
STEP = LENGTH - MOTION
AUDIO_SR = 16000    # wav2vec rate

MODELS = dict(
    unet="Wan2_1-I2V-14B-480p_fp8_e4m3fn_scaled_KJ.safetensors",
    lora="lightx2v_I2V_14B_480p_cfg_step_distill_rank64_bf16.safetensors",
    clip="umt5_xxl_fp8_e4m3fn_scaled.safetensors",
    vae="Wan2_1_VAE_bf16.safetensors",
    patch="wan2.1_infiniteTalk_single_fp16.safetensors",
    audio="wav2vec2-chinese-base_fp16.safetensors",
)


# ------------------------------------------------------------------ planning
def read_mono(path):
    with wave.open(path) as wf:
        sr, n, ch, sw = wf.getframerate(), wf.getnframes(), wf.getnchannels(), wf.getsampwidth()
        raw = wf.readframes(n)
    a = np.frombuffer(raw, dtype={1: np.int8, 2: np.int16, 4: np.int32}[sw]).astype(np.float32)
    a /= float(2 ** (8 * sw - 1))
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def resample(a, sr, to):
    if sr == to:
        return a
    n = int(round(len(a) * to / sr))
    return np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)


def write_wav16(path, a):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(AUDIO_SR)
        wf.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def plan(wav_path):
    a, sr = read_mono(wav_path)
    secs = len(a) / sr
    frames = math.ceil(secs * FPS)
    passes = 1 + max(0, math.ceil((frames - LENGTH) / STEP))
    return secs, frames, passes


def prepare(image, wav_path, job_dir, width=512, height=592, prompt=None, steps=6, seed=42):
    """Cut the narration into per-pass chunks and write job.json. Safe to call again."""
    os.makedirs(job_dir, exist_ok=True)
    a, sr = read_mono(wav_path)
    a = resample(a, sr, AUDIO_SR)
    secs, frames, passes = plan(wav_path)
    chunk_len = int(LENGTH / FPS * AUDIO_SR)
    names = []
    for p in range(passes):
        s = int(p * STEP / FPS * AUDIO_SR)
        c = a[s:s + chunk_len]
        if len(c) < chunk_len:
            c = np.concatenate([c, np.zeros(chunk_len - len(c), np.float32)])
        name = f"chunk_{p:02d}.wav"
        write_wav16(os.path.join(job_dir, name), c)
        names.append(name)
    job = dict(image=os.path.abspath(image), narration=os.path.abspath(wav_path), seconds=secs, frames=frames,
               passes=passes, chunks=names, width=width, height=height, steps=steps, seed=seed,
               prompt=prompt or "A person talks to the camera with natural head movement and clear lip movement.")
    with open(os.path.join(job_dir, "job.json"), "w") as fh:
        json.dump(job, fh, indent=2)
    return job


# ------------------------------------------------------------------ ComfyUI prompt for one pass
def pass_prompt(job, p, image_name, audio_name, prev_frames, prefix):
    """API-format prompt. prev_frames: list of 'subfolder/file.png [output]' names (empty for pass 0)."""
    g = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": MODELS["unet"], "weight_dtype": "default"}},
        "2": {"class_type": "LoraLoaderModelOnly", "inputs": {"model": ["1", 0], "lora_name": MODELS["lora"], "strength_model": 1.0}},
        "3": {"class_type": "CLIPLoader", "inputs": {"clip_name": MODELS["clip"], "type": "wan", "device": "default"}},
        "4": {"class_type": "VAELoader", "inputs": {"vae_name": MODELS["vae"]}},
        "5": {"class_type": "ModelPatchLoader", "inputs": {"name": MODELS["patch"]}},
        "6": {"class_type": "AudioEncoderLoader", "inputs": {"audio_encoder_name": MODELS["audio"]}},
        "7": {"class_type": "LoadAudio", "inputs": {"audio": audio_name}},
        "8": {"class_type": "AudioEncoderEncode", "inputs": {"audio_encoder": ["6", 0], "audio": ["7", 0]}},
        "9": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "10": {"class_type": "CLIPTextEncode", "inputs": {"clip": ["3", 0], "text": job["prompt"]}},
        "11": {"class_type": "ConditioningZeroOut", "inputs": {"conditioning": ["10", 0]}},
        "12": {"class_type": "WanInfiniteTalkToVideo", "inputs": {
            "mode": "single_speaker", "model": ["2", 0], "model_patch": ["5", 0], "positive": ["10", 0],
            "negative": ["11", 0], "vae": ["4", 0], "width": job["width"], "height": job["height"], "length": LENGTH,
            "audio_encoder_output_1": ["8", 0], "motion_frame_count": MOTION, "audio_scale": 1.0, "start_image": ["9", 0]}},
        "13": {"class_type": "KSamplerSelect", "inputs": {"sampler_name": "euler"}},
        "14": {"class_type": "CFGGuider", "inputs": {"model": ["12", 0], "positive": ["12", 1], "negative": ["12", 2], "cfg": 1.0}},
        "15": {"class_type": "BasicScheduler", "inputs": {"model": ["12", 0], "scheduler": "normal", "steps": job["steps"], "denoise": 1.0}},
        "16": {"class_type": "RandomNoise", "inputs": {"noise_seed": job["seed"] + p}},
        "17": {"class_type": "SamplerCustomAdvanced", "inputs": {"noise": ["16", 0], "guider": ["14", 0], "sampler": ["13", 0],
                                                               "sigmas": ["15", 0], "latent_image": ["12", 3]}},
        "18": {"class_type": "VAEDecode", "inputs": {"samples": ["17", 0], "vae": ["4", 0]}},
        "19": {"class_type": "CreateVideo", "inputs": {"images": ["18", 0], "fps": FPS}},
        "20": {"class_type": "SaveVideo", "inputs": {"video": ["19", 0], "filename_prefix": f"{prefix}/pass_{p:02d}",
                                                   "format": "auto", "codec": "auto"}},
        "21": {"class_type": "ImageFromBatch", "inputs": {"image": ["18", 0], "batch_index": LENGTH - MOTION, "length": MOTION}},
        "22": {"class_type": "SaveImage", "inputs": {"images": ["21", 0], "filename_prefix": f"{prefix}/tail_{p:02d}"}},
    }
    if prev_frames:
        last = None
        for i, name in enumerate(prev_frames):
            nid = str(100 + i)
            g[nid] = {"class_type": "LoadImage", "inputs": {"image": name}}
            if last is None:
                last = [nid, 0]
            else:
                bid = str(200 + i)
                g[bid] = {"class_type": "ImageBatch", "inputs": {"image1": last, "image2": [nid, 0]}}
                last = [bid, 0]
        g["12"]["inputs"]["previous_frames"] = last
    return g


# ------------------------------------------------------------------ talking to ComfyUI
def comfy_url():
    return os.environ.get("COMFY_URL", "http://127.0.0.1:8188").rstrip("/")


def reachable():
    try:
        urllib.request.urlopen(comfy_url() + "/system_stats", timeout=3).read()
        return True
    except Exception:
        return False


def _post(path, data, headers):
    req = urllib.request.Request(comfy_url() + path, data=data, headers=headers, method="POST")
    return json.loads(urllib.request.urlopen(req, timeout=60).read())


def upload(path, subfolder):
    """Put a file in ComfyUI's input folder. Returns the name LoadImage/LoadAudio expect."""
    bnd = uuid.uuid4().hex
    name = os.path.basename(path)
    body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"subfolder\"\r\n\r\n{subfolder}\r\n"
            f"--{bnd}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n"
            f"--{bnd}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{name}\"\r\n"
            f"Content-Type: application/octet-stream\r\n\r\n").encode() + open(path, "rb").read() + f"\r\n--{bnd}--\r\n".encode()
    r = _post("/upload/image", body, {"Content-Type": f"multipart/form-data; boundary={bnd}"})
    return f"{r['subfolder']}/{r['name']}" if r.get("subfolder") else r["name"]


def queue(prompt):
    r = _post("/prompt", json.dumps({"prompt": prompt, "client_id": "scs-local-avatar"}).encode(),
              {"Content-Type": "application/json"})
    if r.get("node_errors"):
        raise RuntimeError(f"ComfyUI rejected the job: {r['node_errors']}")
    return r["prompt_id"]


def wait(pid, poll=10):
    while True:
        h = json.loads(urllib.request.urlopen(f"{comfy_url()}/history/{pid}", timeout=30).read())
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI job failed: {json.dumps(st.get('messages', []))[-800:]}")
            if st.get("completed"):
                return h[pid]["outputs"]
        time.sleep(poll)


def download(item, dest):
    q = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item.get("subfolder", ""), "type": item.get("type", "output")})
    with urllib.request.urlopen(f"{comfy_url()}/view?{q}", timeout=120) as r, open(dest, "wb") as fh:
        fh.write(r.read())


# ------------------------------------------------------------------ joining the passes
def assemble(pass_videos, narration_wav, frames, out):
    """Drop the 9 repeated frames at the start of each later pass, join, trim, add the narration."""
    parts = []
    for p, v in enumerate(pass_videos):
        start = 0 if p == 0 else MOTION
        parts.append(f"[{p}:v]trim=start_frame={start},setpts=PTS-STARTPTS[v{p}]")
    joined = "".join(f"[v{p}]" for p in range(len(pass_videos)))
    filt = ";".join(parts) + f";{joined}concat=n={len(pass_videos)}:v=1:a=0,trim=end_frame={frames},setpts=PTS-STARTPTS[v]"
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for v in pass_videos:
        cmd += ["-i", v]
    cmd += ["-i", narration_wav, "-filter_complex", filt, "-map", "[v]", "-map", f"{len(pass_videos)}:a",
            "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", str(FPS),
            "-c:a", "aac", "-b:a", "160k", "-shortest", out]
    subprocess.run(cmd, check=True)
    return out


def render(image, wav_path, out, job_dir, width=512, height=592, prompt=None, log=print):
    """Full local render through ComfyUI's HTTP API. Resumes from finished passes if re-run."""
    job = prepare(image, wav_path, job_dir, width, height, prompt)
    tag = os.path.basename(os.path.normpath(job_dir))
    prefix = f"scs_avatar/{tag}"
    log(f"  avatar (local): {job['seconds']:.0f}s of narration -> {job['passes']} InfiniteTalk passes in ComfyUI")
    img_name = upload(image, prefix)
    state_path = os.path.join(job_dir, "state.json")
    state = json.load(open(state_path)) if os.path.exists(state_path) else {}
    videos = []
    for p in range(job["passes"]):
        vid_local = os.path.join(job_dir, f"pass_{p:02d}.mp4")
        key = f"pass_{p:02d}"
        if key in state and os.path.exists(vid_local):
            videos.append(vid_local)
            continue
        t0 = time.time()
        aud = upload(os.path.join(job_dir, job["chunks"][p]), prefix)
        prev = state.get(f"tail_{p - 1:02d}", []) if p else []
        pid = queue(pass_prompt(job, p, img_name, aud, prev, prefix))
        outs = wait(pid)
        vid = next(i for o in outs.values() for i in o.get("images", []) + o.get("videos", [])
                   if i["filename"].endswith(".mp4"))
        download(vid, vid_local)
        tails = sorted((i for o in outs.values() for i in o.get("images", []) if i["filename"].endswith(".png")),
                       key=lambda i: i["filename"])
        state[f"tail_{p:02d}"] = [f"{i['subfolder']}/{i['filename']} [output]" for i in tails]
        state[key] = vid["filename"]
        json.dump(state, open(state_path, "w"), indent=2)
        videos.append(vid_local)
        log(f"  avatar (local): pass {p + 1}/{job['passes']} done in {time.time() - t0:.0f}s")
    assemble(videos, wav_path, job["frames"], out)
    log(f"  avatar (local): saved {os.path.basename(out)}")
    return out


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    img, wav, out = sys.argv[1:4]
    if not reachable():
        sys.exit(f"ComfyUI isn't answering at {comfy_url()}. Open ComfyUI Desktop and try again.")
    render(img, wav, out, os.path.splitext(out)[0] + "_job")
