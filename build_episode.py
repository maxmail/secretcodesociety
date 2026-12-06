#!/usr/bin/env python3
"""
Secret Code Society - episode builder.

Usage:   python build_episode.py episode01.json

Swap a placeholder: drop your photo in photos/ with the same name
(any of .jpg .jpeg .png .webp, any size). The newest file for a name wins.
Swap a voice line: put your own recording at audio/scene01.wav (scene02.wav ...).
The scene re-times itself to fit.

Voice: if .env has ELEVENLABS_API_KEY, Handler is voiced by ElevenLabs (with exact
word timing for captions). Otherwise a free offline placeholder voice (piper) is used.

Needs: Python 3.10+, ffmpeg on PATH, pip install pillow numpy
       (pip install piper-tts only if you want the offline placeholder voice)
"""
import base64
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import sys
import urllib.error
import urllib.request
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
SR = 48000
ROOT = os.path.dirname(os.path.abspath(__file__))
PHOTOS = os.path.join(ROOT, "photos")
AUDIO = os.path.join(ROOT, "audio")
BUILD = os.environ.get("SCS_BUILD_DIR") or os.path.join(tempfile.gettempdir(), "scs_build")  # scratch, outside the project
FONTDIR = os.path.join(ROOT, "fonts")

BLACK = (14, 12, 10)
GOLD = (212, 166, 58)
CREAM = (242, 230, 201)
RED = (179, 38, 30)
INK = (38, 30, 24)

# Shorts safe layout
AV_X, AV_Y, AV_S = 40, 1250, 330          # avatar box (your avatar video goes here)
TITLE_Y, STAMP_Y = 740, 360                # opening title card and its stamp
AV_UNDER = False                           # True: draw the avatar under titles, notes and captions
AV_W, AV_H = AV_S, AV_S                     # box width/height; an episode can set "avatar_box": [x, y, w, h]
CAP_CX, CAP_TOP, CAP_W = 520, 1030, 860   # captions
PHOTO_SRC = (1296, 2304)                  # photos are cover-fit to this before motion


def font(name, size):
    files = {
        "anton": "Anton-Regular.ttf",
        "archivo": "ArchivoBlack-Regular.ttf",
        "mono": "AnonymousPro-Bold.ttf",
        "sans": "Montserrat[wght].ttf",
    }
    path = os.path.join(FONTDIR, files[name])
    f = ImageFont.truetype(path, size)
    if name == "sans":
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


def tsize(f, s):
    b = f.getbbox(s)
    return b[2] - b[0], b[3] - b[1], b[0], b[1]


def ease(p):
    p = min(max(p, 0.0), 1.0)
    return p * p * (3 - 2 * p)


# ---------------------------------------------------------------- photos
def find_photo(stem):
    hits = []
    for ext in (".jpg", ".jpeg", ".png", ".webp", ".JPG", ".JPEG", ".PNG"):
        p = os.path.join(PHOTOS, stem + ext)
        if os.path.exists(p):
            hits.append(p)
    return max(hits, key=os.path.getmtime) if hits else None


def make_placeholder(idx, stem, label, note):
    w, h = PHOTO_SRC
    tints = [(40, 52, 64), (58, 44, 36), (44, 56, 44), (60, 48, 30),
             (52, 40, 52), (36, 48, 60), (56, 50, 40), (46, 40, 36)]
    t = tints[idx % len(tints)]
    y = np.linspace(0, 1, h)[:, None, None]
    base = np.array(t, float)[None, None, :]
    arr = base * (1.25 - 0.55 * y) * np.ones((h, w, 3))
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(-h, w, 90):  # faint diagonal hatching
        d.line([(x, 0), (x + h, h)], fill=(255, 255, 255, 10), width=3)
    m = 90
    for i in range(m, w - m, 40):  # dashed border
        d.line([(i, m), (i + 22, m)], fill=GOLD + (150,), width=5)
        d.line([(i, h - m), (i + 22, h - m)], fill=GOLD + (150,), width=5)
    for j in range(m, h - m, 40):
        d.line([(m, j), (m, j + 22)], fill=GOLD + (150,), width=5)
        d.line([(w - m, j), (w - m, j + 22)], fill=GOLD + (150,), width=5)
    cx, cy = w // 2, 560  # camera glyph
    d.rounded_rectangle([cx - 150, cy - 95, cx + 150, cy + 105], 28, outline=CREAM + (200,), width=10)
    d.rectangle([cx - 60, cy - 130, cx + 40, cy - 95], fill=CREAM + (200,))
    d.ellipse([cx - 62, cy - 52, cx + 62, cy + 72], outline=CREAM + (200,), width=10)

    def center(text, f, yy, fill):
        tw, th, ox, oy = tsize(f, text)
        d.text((cx - tw / 2 - ox, yy - oy), text, font=f, fill=fill)
        return yy + th

    yy = center(f"SHOT {idx + 1:02d}", font("mono", 44), 720, GOLD)
    yy = center("PLACEHOLDER PHOTO", font("anton", 92), yy + 30, CREAM)
    yy = center(label.upper(), font("archivo", 50), yy + 30, CREAM)
    f_note = font("sans", 36)
    words, line, lines = note.split(), "", []
    for wd in words:
        test = (line + " " + wd).strip()
        if tsize(f_note, test)[0] > w - 320:
            lines.append(line)
            line = wd
        else:
            line = test
    lines.append(line)
    yy += 30
    for ln in lines:
        yy = center(ln, f_note, yy, (230, 222, 205)) + 14
    yy = center((os.path.relpath(PHOTOS, ROOT).replace(os.sep, "/") + f"/{stem}.jpg"), font("mono", 36), yy + 30, GOLD)
    center("Shoot vertical 9:16", font("sans", 32), yy + 24, (200, 192, 178))
    return img


def load_photo(idx, sc):
    os.makedirs(PHOTOS, exist_ok=True)
    p = find_photo(sc["photo"])
    if p is None:
        img = make_placeholder(idx, sc["photo"], sc.get("photo_label", sc["photo"]), sc.get("photo_note", ""))
        p = os.path.join(PHOTOS, sc["photo"] + ".png")
        img.save(p)
    from PIL import ImageOps
    img = ImageOps.exif_transpose(Image.open(p)).convert("RGB")
    tw, th = PHOTO_SRC
    if sc.get("fit") == "contain":
        # whole image on a blurred, darkened copy of itself (for graphics and objects that must not be cropped)
        s = max(tw / img.width, th / img.height)
        bg = img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)
        l, t = (bg.width - tw) // 2, (bg.height - th) // 2
        bg = bg.crop((l, t, l + tw, t + th)).filter(ImageFilter.GaussianBlur(40))
        bg = Image.blend(Image.new("RGB", (tw, th), (0, 0, 0)), bg, 0.45)
        k = tw * sc.get("contain_width", 0.86) / img.width
        if sc.get("contain_max_h"):  # keep tall (portrait) photos inside the panel
            k = min(k, th * sc["contain_max_h"] / img.height)
        fg = img.resize((int(img.width * k), int(img.height * k)), Image.LANCZOS)
        bg.paste(fg, ((tw - fg.width) // 2, int(th * sc.get("contain_y", 0.40) - fg.height / 2)))
        return bg
    # cover the frame but keep any extra width/height, so "pan" can sweep across wide photos
    s = max(tw / img.width, th / img.height)
    return img.resize((math.ceil(img.width * s), math.ceil(img.height * s)), Image.LANCZOS)


# ---------------------------------------------------------------- audio
def read_wav(path):
    os.makedirs(BUILD, exist_ok=True)
    tmp = os.path.join(BUILD, "read_tmp.wav")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), tmp], check=True)
    with wave.open(tmp) as wf:
        a = np.frombuffer(wf.readframes(wf.getnframes()), np.int16).astype(np.float32) / 32768
    return a


def ensure_voice(name):
    vdir = os.path.join(ROOT, "voices")
    os.makedirs(vdir, exist_ok=True)
    onnx = os.path.join(vdir, name + ".onnx")
    lang, region_rest = name.split("-", 1)[0], name.split("-", 1)[1]
    speaker, quality = region_rest.rsplit("-", 1)
    base = f"https://huggingface.co/rhasspy/piper-voices/resolve/main/{lang.split('_')[0]}/{lang}/{speaker}/{quality}/"
    for f in (name + ".onnx", name + ".onnx.json"):
        p = os.path.join(vdir, f)
        if not os.path.exists(p):
            print("downloading voice", f)
            urllib.request.urlretrieve(base + f, p)
    return onnx


def load_env():
    p = os.path.join(ROOT, ".env")
    if not os.path.exists(p):
        return
    for line in open(p, encoding="utf-8-sig"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v:
            os.environ.setdefault(k.strip(), v)


def eleven(text, ep):
    """ElevenLabs speech + character timing. Cached, so re-runs cost nothing."""
    key = os.environ["ELEVENLABS_API_KEY"].strip()
    voice = os.environ.get("ELEVENLABS_VOICE_ID") or ep.get("elevenlabs_voice_id") or "JBFqnCBsd6RMkjVDRZzb"
    model = os.environ.get("ELEVENLABS_MODEL") or ep.get("elevenlabs_model") or "eleven_multilingual_v2"
    settings = ep.get("elevenlabs_settings", {"stability": 0.5, "similarity_boost": 0.75, "style": 0.2, "speed": 1.0})
    d = os.path.join(AUDIO, "eleven")
    os.makedirs(d, exist_ok=True)
    h = hashlib.md5(f"{voice}|{model}|{json.dumps(settings, sort_keys=True)}|{text}".encode()).hexdigest()[:12]
    mp3, js = os.path.join(d, h + ".mp3"), os.path.join(d, h + ".json")
    if not (os.path.exists(mp3) and os.path.exists(js)):
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
        body = json.dumps({"text": text, "model_id": model, "voice_settings": settings}).encode()
        req = urllib.request.Request(url, data=body, method="POST", headers={
            "xi-api-key": key, "Content-Type": "application/json", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                res = json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:400]
            sys.exit(f"ElevenLabs error {e.code}: {msg}\n(401 = check the key in .env; 4xx about voice = check ELEVENLABS_VOICE_ID)")
        with open(mp3, "wb") as fh:
            fh.write(base64.b64decode(res["audio_base64"]))
        with open(js, "w", encoding="utf-8") as fh:
            json.dump(res.get("alignment") or {}, fh)
        print(f"  ElevenLabs voiced: {text[:50]}...")
    align = json.load(open(js, encoding="utf-8"))
    return mp3, (align if align.get("characters") else None)


def tts(text, ep):
    os.makedirs(os.path.join(AUDIO, "tts"), exist_ok=True)
    key = hashlib.md5(f"{ep['voice']}|{ep['length_scale']}|{text}".encode()).hexdigest()[:12]
    out = os.path.join(AUDIO, "tts", key + ".wav")
    if not os.path.exists(out):
        onnx = ensure_voice(ep["voice"])
        subprocess.run([sys.executable, "-m", "piper", "-m", onnx, "--length-scale", str(ep["length_scale"]),
                        "-f", out], input=text.encode(), check=True, capture_output=True)
    return out


# ---------------------------------------------------------------- avatar (fal.ai)
AVATAR_MODELS = {   # key: (fal model id, USD per output second)
    "flashtalk": ("fal-ai/flashtalk", 0.02),
    "kling": ("fal-ai/kling-video/ai-avatar/v2/standard", 0.0562),
    "sync3": ("fal-ai/sync-lipsync/v3/image-to-video", 0.1333),
    "local": (None, 0.0),   # InfiniteTalk in ComfyUI on this PC (tools/local_avatar.py), free
}
AVATAR_DIR = os.path.join(ROOT, "avatar")


# per-season host settings (set from the episode file in main)
HOST_NAME = "HANDLER"
HOST_IMAGE = "handler"
FILE_LABEL = "CASE FILE"
PRESENTED_BY = ""
AVATAR_PROMPT = ""


def handler_image():
    for n in (HOST_IMAGE + ".png", HOST_IMAGE + ".jpg", HOST_IMAGE + ".jpeg", HOST_IMAGE + ".webp"):
        p = os.path.join(ROOT, n)
        if os.path.exists(p):
            return p
    return None


def write_wav(path, a):
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def avatar_clip(model, image, audio_wav, spend):
    """Lip-synced Handler clip from fal.ai, or free on your own GPU with model "local" (ComfyUI).
    Cached in avatar/, so each clip is paid for (or rendered) once."""
    h = hashlib.md5(open(image, "rb").read() + open(audio_wav, "rb").read()).hexdigest()[:12]
    os.makedirs(AVATAR_DIR, exist_ok=True)
    out = os.path.join(AVATAR_DIR, f"{model}_{h}.mp4")
    if os.path.exists(out):
        print(f"  avatar ({model}): using saved clip {os.path.basename(out)}")
        return out
    if model == "local":
        return local_avatar_clip(image, audio_wav, out, h)
    fal_id, rate = AVATAR_MODELS[model]
    with wave.open(audio_wav) as wf:
        secs = wf.getnframes() / wf.getframerate()
    cost = secs * rate
    pend_file = out[:-4] + ".pending"
    has_pending = os.path.exists(pend_file) and open(pend_file).read().strip()
    if not spend and not has_pending:
        print(f"  avatar ({model}): NOT generated. Would cost about ${cost:.2f} ({secs:.0f}s x ${rate}/s). "
              f"Re-run with --spend to approve.")
        return None
    if not os.environ.get("FAL_KEY"):
        sys.exit("FAL_KEY missing from .env")
    import fal_client  # pip install fal-client
    import time
    pend = out[:-4] + ".pending"
    if os.path.exists(pend) and open(pend).read().strip():
        req_id = open(pend).read().strip()
        print(f"  avatar ({model}): already paid for, checking job {req_id[:8]}... (no new charge)")
    else:
        print(f"  avatar ({model}): uploading and generating, about ${cost:.2f}...")
        img_url = fal_client.upload_file(image)
        aud_url = fal_client.upload_file(audio_wav)
        args = {"image_url": img_url, "audio_url": aud_url}
        if model == "kling":
            args["prompt"] = AVATAR_PROMPT or "A calm, friendly spy chief speaking to camera with subtle natural head movement."
        req_id = fal_client.submit(fal_id, arguments=args).request_id
        with open(pend, "w") as fh:
            fh.write(req_id)  # ticket saved first, so a timeout never means paying twice
    deadline = time.time() + float(os.environ.get("AVATAR_WAIT", "140"))
    while True:
        st = fal_client.status(fal_id, req_id)
        if type(st).__name__ == "Completed":
            break
        if time.time() > deadline:
            print(f"  avatar ({model}): still generating ({type(st).__name__}). Run the same command again to collect it.")
            return None
        time.sleep(5)
    res = fal_client.result(fal_id, req_id)
    url = res["video"]["url"]
    tmp = os.path.join(BUILD, "avatar_dl.mp4")
    urllib.request.urlretrieve(url, tmp)
    shutil.copyfile(tmp, out)
    with open(pend, "w") as fh:
        fh.write("")  # cleared (can't delete files in this folder)
    print(f"  avatar ({model}): saved {os.path.basename(out)}")
    return out


def local_avatar_clip(image, audio_wav, out, h):
    """Free avatar from InfiniteTalk in ComfyUI Desktop (tools/local_avatar.py). Slow: ~1.5 min per second of video."""
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import local_avatar
    job_dir = os.path.join(AVATAR_DIR, "local_jobs", h)
    # keep a copy of the narration with the job, so the clip can be rendered later without rebuilding
    os.makedirs(job_dir, exist_ok=True)
    wav_keep = os.path.join(job_dir, "narration.wav")
    shutil.copyfile(audio_wav, wav_keep)
    w = 512
    hgt = max(16, int(round(w * AV_H / AV_W / 16)) * 16)
    if not local_avatar.reachable():
        job = local_avatar.prepare(image, wav_keep, job_dir, w, hgt, AVATAR_PROMPT or None)
        print(f"  avatar (local): ComfyUI isn't answering at {local_avatar.comfy_url()}. Open ComfyUI Desktop and run "
              f"the same command again ({job['passes']} passes, roughly {job['passes'] * 5} minutes). Using the placeholder box for now.")
        return None
    return local_avatar.render(image, wav_keep, out, job_dir, w, hgt, AVATAR_PROMPT or None)


def avatar_crop(path):
    """Square head-and-shoulders crop that works for square, tall, or wide clips."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                          "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip().split(",")
    iw, ih = int(out[0]), int(out[1])
    if AV_H != AV_W:           # non-square box: largest box-shaped crop, centered, from the top
        a = AV_W / AV_H
        if iw / ih > a:
            cw = int(ih * a)
            return f"crop={cw}:{ih}:{(iw - cw) // 2}:0"
        ch = min(ih, int(iw / a))
        return f"crop={iw}:{ch}:0:0"
    if ih > iw * 1.2:          # tall clip: full width, from near the top
        side = iw
        x, y = 0, int((ih - side) * 0.10)
    else:                      # square or wide: zoom a little, keep face high
        side = int(min(iw, ih) * 0.82)
        x, y = (iw - side) // 2, int((ih - side) * 0.12)
    return f"crop={side}:{side}:{x}:{y}"


class AvatarReader:
    """Streams the avatar clip as square frames for the Handler box, in order."""
    def __init__(self, path, size, height=None):
        self.size, self.h = size, height or size
        vf = f"fps={FPS},{avatar_crop(path)},scale={size}:{self.h}:flags=lanczos"
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-vf", vf, "-f", "rawvideo",
                                   "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.idx, self.last = -1, None

    def read(self, idx):
        n, size = self.size, self.h
        while self.idx < idx:
            buf = self.p.stdout.read(n * size * 3)
            if len(buf) < n * size * 3:
                break
            self.last = Image.frombytes("RGB", (n, size), buf)
            self.idx += 1
        return self.last


def avatar_box_overlay():
    L = rgba((W, H))
    d = ImageDraw.Draw(L)
    x, y0, s, sh = AV_X, AV_Y, AV_W, AV_H
    d.rounded_rectangle([x, y0, x + s, y0 + sh], 26, outline=GOLD, width=5)
    fp = font("archivo", 30)
    tw = tsize(fp, HOST_NAME)[0]
    d.rounded_rectangle([x + s / 2 - tw / 2 - 22, y0 + sh - 22, x + s / 2 + tw / 2 + 22, y0 + sh + 30], 8, fill=GOLD)
    d.text((x + s / 2 - tw / 2, y0 + sh - 18), HOST_NAME, font=fp, fill=BLACK)
    return L


def avatar_test(ep, timeline, narr, models, seconds, spend):
    """Short paid comparison: the same opening lines through several models, side by side."""
    img = handler_image()
    if not img:
        sys.exit("handler.png not found")
    wav = os.path.join(BUILD, "handler_voice_test.wav")
    write_wav(wav, narr[: int(seconds * SR)])
    clips = []
    for m in models:
        c = avatar_clip(m, img, wav, spend)
        if c:
            clips.append((m, c))
    if len(clips) < 1:
        return
    S = 480
    inputs, filters = [], []
    for i, (m, c) in enumerate(clips):
        inputs += ["-i", c]
        filters.append(f"[{i}:v]fps={FPS},{avatar_crop(c)},"
                       f"scale={S}:{S},drawtext=fontfile='{os.path.join(FONTDIR, 'ArchivoBlack-Regular.ttf')}':"
                       f"text='{m.upper()}':x=20:y=20:fontsize=34:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=10[v{i}]")
    stack = "".join(f"[v{i}]" for i in range(len(clips)))
    fc = ";".join(filters) + (f";{stack}hstack=inputs={len(clips)}[out]" if len(clips) > 1 else ";[v0]null[out]")
    tmp = os.path.join(BUILD, "avatar_compare.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-i", wav, "-filter_complex", fc, "-map", "[out]",
                    "-map", f"{len(clips)}:a", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", tmp], check=True)
    out = os.path.join(AVATAR_DIR, "avatar_comparison.mp4")
    shutil.copyfile(tmp, out)
    print("comparison video:", out)


def sfx(kind):
    if kind == "thud":
        t = np.arange(int(0.6 * SR)) / SR
        boom = np.sin(2 * np.pi * (48 + 40 * np.exp(-t * 18)) * t) * np.exp(-t * 7)
        noise = np.random.default_rng(1).normal(0, 1, t.size) * np.exp(-t * 40)
        noise = np.convolve(noise, np.ones(12) / 12, "same")
        return 0.9 * boom + 0.5 * noise
    if kind == "click":
        t = np.arange(int(0.03 * SR)) / SR
        n = np.random.default_rng(2).normal(0, 1, t.size) * np.exp(-t * 260)
        return 0.35 * n
    if kind == "whoosh":
        t = np.arange(int(0.45 * SR)) / SR
        n = np.random.default_rng(3).normal(0, 1, t.size)
        k = np.convolve(n, np.ones(30) / 30, "same")
        env = np.sin(np.pi * t / t[-1]) ** 2
        return 0.6 * k * env
    return np.zeros(1)


def music(total):
    t = np.arange(int(total * SR)) / SR
    lfo = 0.7 + 0.3 * np.sin(2 * np.pi * 0.2 * t)
    drone = (0.5 * np.sin(2 * np.pi * 55 * t) + 0.3 * np.sin(2 * np.pi * 82.4 * t)
             + 0.18 * np.sin(2 * np.pi * 110.3 * t)) * lfo
    m = drone * 0.5
    pulse = sfx("thud") * 0.35
    tick = sfx("click") * 0.6
    for beat in np.arange(0.0, total, 1.0):
        i = int(beat * SR)
        seg = pulse[: len(m) - i]
        m[i:i + len(seg)] += seg
    for beat in np.arange(0.5, total, 1.0):
        i = int(beat * SR)
        seg = tick[: len(m) - i]
        m[i:i + len(seg)] += seg
    return m


# ---------------------------------------------------------------- graphics
def rgba(size):
    return Image.new("RGBA", size, (0, 0, 0, 0))


def static_layer(ep, live_avatar=False):
    L = rgba((W, H))
    a = np.zeros((H, W), np.float32)
    y = np.arange(H)[:, None]
    a += np.clip((380 - y) / 380, 0, 1) * 170
    a += np.clip((y - 820) / 1100, 0, 1) ** 1.2 * 215
    xx = (np.arange(W)[None, :] - W / 2) / (W / 2)
    yy = (y - H / 2) / (H / 2)
    a += np.clip((xx ** 2 + yy ** 2 - 0.55), 0, 1) * 120
    shade = np.zeros((H, W, 4), np.uint8)
    shade[..., 3] = np.clip(a, 0, 235).astype(np.uint8)
    L = Image.fromarray(shade, "RGBA")
    d = ImageDraw.Draw(L)
    # header
    f1, f2 = font("archivo", 34), font("mono", 34)
    d.ellipse([48, 86, 70, 108], fill=RED)
    d.text((86, 78), "SECRET CODE SOCIETY", font=f1, fill=CREAM)
    w1 = tsize(f1, "SECRET CODE SOCIETY")[0]
    d.text((86 + w1 + 22, 82), f"{FILE_LABEL} {ep['case']}", font=f2, fill=GOLD)
    # avatar placeholder box
    x, y0, s = AV_X, AV_Y, AV_S
    if live_avatar:
        return L
    if AV_W != AV_H and handler_image():
        # non-square box with no live clip yet: show the host's still picture (preview only)
        im = Image.open(handler_image()).convert("RGB")
        a = AV_W / AV_H
        if im.width / im.height > a:
            cw = int(im.height * a); im = im.crop(((im.width - cw) // 2, 0, (im.width - cw) // 2 + cw, im.height))
        else:
            im = im.crop((0, 0, im.width, int(im.width / a)))
        im = im.resize((AV_W, AV_H), Image.LANCZOS)
        m = Image.new("L", (AV_W, AV_H), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, AV_W - 1, AV_H - 1], 26, fill=255)
        L.paste(im, (AV_X, AV_Y), m)
        d.rounded_rectangle([AV_X, AV_Y, AV_X + AV_W, AV_Y + AV_H], 26, outline=GOLD, width=5)
        fp = font("archivo", 30)
        tw = tsize(fp, HOST_NAME)[0]
        d.rounded_rectangle([AV_X + AV_W / 2 - tw / 2 - 22, AV_Y + AV_H - 22, AV_X + AV_W / 2 + tw / 2 + 22, AV_Y + AV_H + 30], 8, fill=GOLD)
        d.text((AV_X + AV_W / 2 - tw / 2, AV_Y + AV_H - 18), HOST_NAME, font=fp, fill=BLACK)
        return L
    d.rounded_rectangle([x, y0, x + s, y0 + s], 26, fill=(22, 20, 18, 235), outline=GOLD, width=5)
    sil = (70, 64, 58, 255)
    d.ellipse([x + s / 2 - 62, y0 + 58, x + s / 2 + 62, y0 + 182], fill=sil)
    d.pieslice([x + s / 2 - 130, y0 + 190, x + s / 2 + 130, y0 + 420], 180, 360, fill=sil)
    fa = font("mono", 24)
    tw = tsize(fa, "AVATAR GOES HERE")[0]
    d.text((x + s / 2 - tw / 2, y0 + 22), "AVATAR GOES HERE", font=fa, fill=(170, 160, 145))
    fp = font("archivo", 30)
    tw = tsize(fp, HOST_NAME)[0]
    d.rounded_rectangle([x + s / 2 - tw / 2 - 22, y0 + s - 22, x + s / 2 + tw / 2 + 22, y0 + s + 30], 8, fill=GOLD)
    d.text((x + s / 2 - tw / 2, y0 + s - 18), HOST_NAME, font=fp, fill=BLACK)
    return L


def label_img(text):
    lines = text.split("\n")
    f1, f2 = font("archivo", 36), font("sans", 30)
    sizes = [tsize(f1 if i == 0 else f2, ln) for i, ln in enumerate(lines)]
    w = max(s[0] for s in sizes) + 70
    h = sum(s[1] for s in sizes) + 40 + 14 * (len(lines) - 1)
    im = rgba((w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=(10, 9, 8, 200))
    d.rectangle([0, 0, 10, h], fill=GOLD)
    yy = 20
    for i, ln in enumerate(lines):
        f = f1 if i == 0 else f2
        tw, th, ox, oy = sizes[i]
        d.text((38 - ox, yy - oy), ln, font=f, fill=CREAM if i == 0 else GOLD)
        yy += th + 14
    return im


def caption_chunks(show):
    words = show.split()
    chunks, cur = [], []
    for wd in words:
        cur.append(wd)
        plain = " ".join(cur).replace("*", "")
        abbrev = re.fullmatch(r"\*?([A-Z]\.)+\*?", wd) is not None
        if len(cur) >= 4 or len(plain) >= 20 or (wd.rstrip("*").endswith((".", ",", "?", "!")) and not abbrev):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    return chunks


def chunk_bounds(sc, tl):
    """Start/end time (seconds into the scene) of each caption chunk."""
    chunks = caption_chunks(sc["show"])
    lens = np.array([len(" ".join(c).replace("*", "")) + 1 for c in chunks], float)
    fr = np.concatenate([[0], np.cumsum(lens) / lens.sum()])
    al = tl.get("align")
    if not al:
        return chunks, tl["lead"] + fr * tl["vdur"]
    chars = al["characters"]
    st, en = al["character_start_times_seconds"], al["character_end_times_seconds"]
    n = len(chars)
    out = [st[next((i for i in range(n) if chars[i].strip()), 0)]]
    for f in fr[1:-1]:
        i = min(n - 1, int(round(f * n)))
        while i < n - 1 and not (chars[i].strip() and (i == 0 or not chars[i - 1].strip())):
            i += 1  # snap to the start of the next word
        out.append(st[i])
    out.append(en[-1])
    return chunks, tl["lead"] + np.maximum.accumulate(np.array(out, float))


def word_time(sc, tl, word):
    al = tl.get("align")
    if al:
        txt = "".join(al["characters"]).lower()
        k = txt.find(word.lower())
        if k >= 0:
            return tl["lead"] + al["character_start_times_seconds"][k]
    k = max(0, sc["say"].lower().find(word.lower()))
    return tl["lead"] + tl["vdur"] * k / max(1, len(sc["say"])) + 0.1


def caption_img(words):
    f = font("archivo", 66)
    toks = []
    first_star = next((w for w in words if "*" in w), None)
    hl = bool(first_star and not first_star.startswith("*"))  # highlight carried over from previous chunk
    for wd in words:
        start = wd.startswith("*")
        w = wd.strip("*") if not wd.startswith("*") or wd.count("*") == 2 else wd.lstrip("*")
        if start:
            hl = True
        w = wd.replace("*", "")
        toks.append((w, hl))
        if wd.endswith("*") or wd.rstrip(".,!?").endswith("*"):
            hl = False
    space = tsize(f, "a a")[0] - 2 * tsize(f, "a")[0]
    lines, cur, cw = [], [], 0
    for w, h in toks:
        ww = tsize(f, w)[0]
        if cur and cw + space + ww > CAP_W:
            lines.append(cur)
            cur, cw = [], 0
        cur.append((w, h, ww))
        cw += (space if cw else 0) + ww
    lines.append(cur)
    lh = 84
    im = rgba((CAP_W + 40, lh * len(lines) + 30))
    d = ImageDraw.Draw(im)
    for li, ln in enumerate(lines):
        total = sum(t[2] for t in ln) + space * (len(ln) - 1)
        x = (im.width - total) / 2
        for w, h, ww in ln:
            d.text((x, 10 + li * lh), w, font=f, fill=GOLD if h else (250, 246, 236),
                   stroke_width=8, stroke_fill=(8, 7, 6))
            x += ww + space
    return im


def title_img(ep):
    im = rgba((W, 540))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([70, 0, W - 70, 539], 22, fill=(10, 9, 8, 240), outline=GOLD + (200,), width=3)
    f1, f2, f3 = font("archivo", 46), font("anton", 150), font("mono", 46)

    def c(text, f, y, fill, stroke=0):
        tw, th, ox, oy = tsize(f, text)
        d.text((W / 2 - tw / 2 - ox, y - oy), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLACK)
        return y + th

    y = c((PRESENTED_BY.upper() + " PRESENTS") if PRESENTED_BY else "SECRET CODE SOCIETY", f1, 40, GOLD, 4)
    d.line([(W / 2 - 300, y + 26), (W / 2 + 300, y + 26)], fill=GOLD, width=4)
    words = ep["title"].split()
    half = (len(words) + 1) // 2
    y = c(" ".join(words[:half]), f2, y + 56, CREAM, 6)
    y = c(" ".join(words[half:]), f2, y + 20, CREAM, 6)
    c(f"{FILE_LABEL} {ep['case']}", f3, y + 36, GOLD, 4)
    return im


def stamp_img(text):
    f = font("anton", 92)
    tw, th, ox, oy = tsize(f, text)
    im = rgba((tw + 100, th + 90))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([12, 12, im.width - 12, im.height - 12], 14, outline=RED + (235,), width=12)
    d.text((50 - ox, 45 - oy), text, font=f, fill=RED + (235,))
    return im.rotate(12, expand=True, resample=Image.BICUBIC)


def card_base(w, h, angle):
    pad = 40
    sh = rgba((w + 2 * pad, h + 2 * pad))
    ImageDraw.Draw(sh).rounded_rectangle([pad + 10, pad + 18, pad + w + 10, pad + h + 18], 12, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(14))
    card = rgba((w + 2 * pad, h + 2 * pad))
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], 10, fill=CREAM + (255,))
    return sh, card, d, pad


def note_img(lines, sign, nchars):
    w, h = 720, 600
    sh, card, d, pad = card_base(w, h, 3)
    f, fs = font("mono", 84), font("mono", 50)
    shown = nchars
    y = pad + 70
    for ln in lines:
        part = ln[:max(0, shown)]
        shown -= len(ln)
        d.text((pad + 60, y), part, font=f, fill=INK)
        y += 110
    if shown > 0:
        d.text((pad + 60, y + 30), sign[:shown], font=fs, fill=RED)
    im = Image.alpha_composite(sh, card)
    return im.rotate(-3, expand=True, resample=Image.BICUBIC)


def bignum_img(text, sub):
    f = font("anton", 560)
    tw, th, ox, oy = tsize(f, text)
    fs = font("archivo", 50)
    sw, sh_, sox, soy = tsize(fs, sub)
    w = max(tw, sw + 80) + 60
    w += 300
    im = rgba((w, th + 280))
    glow = rgba(im.size)
    ImageDraw.Draw(glow).rounded_rectangle([30, 20, w - 30, im.height - 20], 50, fill=(8, 7, 6, 245))
    im = glow.filter(ImageFilter.GaussianBlur(14))
    d = ImageDraw.Draw(im)
    d.text((w / 2 - tw / 2 - ox, 60 - oy), text, font=f, fill=GOLD, stroke_width=14, stroke_fill=BLACK)
    by = th + 110
    d.rectangle([w / 2 - sw / 2 - 30, by, w / 2 + sw / 2 + 30, by + sh_ + 40], fill=RED)
    d.text((w / 2 - sw / 2 - sox, by + 20 - soy), sub, font=fs, fill=CREAM)
    return im


def codecard_img(title, code, dial):
    w, h = 900, 600
    sh, card, d, pad = card_base(w, h, 0)
    for yy in range(pad + 170, pad + h - 20, 62):
        d.line([(pad + 20, yy), (pad + w - 20, yy)], fill=(150, 175, 205, 160), width=3)
    d.line([(pad, pad + 120), (pad + w, pad + 120)], fill=RED, width=5)
    ft, fc, fd = font("archivo", 52), font("anton", 118), font("mono", 64)
    tw = tsize(ft, title)[0]
    d.text((pad + w / 2 - tw / 2, pad + 36), title, font=ft, fill=RED)
    cw, chh, cox, coy = tsize(fc, code)
    if cw > w - 60:
        fc = font("anton", int(118 * (w - 60) / cw))
        cw, chh, cox, coy = tsize(fc, code)
    d.text((pad + w / 2 - cw / 2 - cox, pad + 210 - coy), code, font=fc, fill=INK)
    dw = tsize(fd, dial)[0]
    d.text((pad + w / 2 - dw / 2, pad + 440), dial, font=fd, fill=INK)
    return Image.alpha_composite(sh, card).rotate(-2, expand=True, resample=Image.BICUBIC)


def pause_img(text):
    f = font("archivo", 46)
    tw, th, ox, oy = tsize(f, text)
    im = rgba((tw + 130, th + 50))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 14, fill=RED + (240,))
    d.rectangle([30, 22, 42, im.height - 22], fill=CREAM)
    d.rectangle([54, 22, 66, im.height - 22], fill=CREAM)
    d.text((92 - ox, 25 - oy), text, font=f, fill=CREAM)
    return im


def outro_img(head, body, nxt):
    im = rgba((W, 470))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([60, 0, W - 60, 469], 22, fill=(10, 9, 8, 240), outline=GOLD + (200,), width=3)
    f1, f2, f3 = font("anton", 130), font("archivo", 44), font("archivo", 44)

    def c(text, f, y, fill, stroke=0):
        tw, th, ox, oy = tsize(f, text)
        d.text((W / 2 - tw / 2 - ox, y - oy), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLACK)
        return y + th, tw, th

    y, _, _ = c(head, f1, 50, GOLD, 6)
    y, _, _ = c(body, f2, y + 30, CREAM, 5)
    tw, th, ox, oy = tsize(f3, nxt)
    y += 70
    d.rounded_rectangle([W / 2 - tw / 2 - 34, y, W / 2 + tw / 2 + 34, y + th + 44], 12, fill=RED)
    d.text((W / 2 - tw / 2 - ox, y + 22 - oy), nxt, font=f3, fill=CREAM)
    return im


def paste(frame, im, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.01:
        return
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        a = im.getchannel("A").point(lambda v: int(v * alpha))
        im = im.copy()
        im.putalpha(a)
    frame.alpha_composite(im, (int(cx - im.width / 2), int(cy - im.height / 2)))


def stamp_anim(t, dur=0.22):
    p = min(max(t / dur, 0), 1)
    return 1 + 0.9 * (1 - p) ** 3, min(1.0, p * 2)


# ---------------------------------------------------------------- build
def main():
    args = sys.argv[1:]
    ep_path = next((a for a in args if a.endswith(".json")), "episode01.json")
    spend = "--spend" in args

    def opt(name, default=None):
        return args[args.index(name) + 1] if name in args and args.index(name) + 1 < len(args) else default
    ep = json.load(open(os.path.join(ROOT, ep_path) if not os.path.isabs(ep_path) else ep_path, encoding="utf-8"))
    global PHOTOS, HOST_NAME, HOST_IMAGE, FILE_LABEL, PRESENTED_BY
    PHOTOS = os.path.join(ROOT, ep.get("photos_dir", "photos"))
    HOST_NAME = ep.get("host_name", "HANDLER").upper()
    HOST_IMAGE = ep.get("host_image", "handler")
    FILE_LABEL = ep.get("file_label", "CASE FILE").upper()
    PRESENTED_BY = ep.get("presented_by", "")
    global AV_X, AV_Y, AV_W, AV_H, AVATAR_PROMPT, AV_UNDER, CAP_TOP, TITLE_Y, STAMP_Y
    TITLE_Y, STAMP_Y = ep.get("title_y", TITLE_Y), ep.get("stamp_y", STAMP_Y)
    AVATAR_PROMPT = ep.get("avatar_prompt", "")
    AV_UNDER = bool(ep.get("avatar_under_overlays"))
    CAP_TOP = ep.get("caption_top", CAP_TOP)
    if ep.get("avatar_box"):
        AV_X, AV_Y, AV_W, AV_H = ep["avatar_box"]
    load_env()
    use_eleven = bool(os.environ.get("ELEVENLABS_API_KEY", "").strip())
    print("voice:", "ElevenLabs" if use_eleven else "offline placeholder (no ELEVENLABS_API_KEY in .env)")
    os.makedirs(BUILD, exist_ok=True)
    scenes = ep["scenes"]

    # 1. audio per scene + timing
    timeline, t0 = [], 0.0
    for i, sc in enumerate(scenes):
        own = os.path.join(AUDIO, f"scene{i + 1:02d}.wav")
        align = None
        if os.path.exists(own):
            src = own
        elif use_eleven:
            src, align = eleven(sc["say"], ep)
        else:
            src = tts(sc["say"], ep)
        voice = read_wav(src)
        lead = sc.get("lead", 0.35)
        vd = len(voice) / SR
        dur = lead + vd + 0.45 + sc.get("hold", 0.3)
        timeline.append(dict(start=t0, dur=dur, lead=lead, vdur=vd, voice=voice, align=align))
        t0 += dur
    total = t0
    print(f"total length {total:.1f}s")

    narr = np.zeros(int(total * SR) + SR)
    fx = np.zeros_like(narr)
    for sc, tl in zip(scenes, timeline):
        i = int((tl["start"] + tl["lead"]) * SR)
        narr[i:i + len(tl["voice"])] += tl["voice"]

    # per-frame loudness for avatar bars
    hop = SR // FPS
    nfr = int(total * FPS) + 2
    rms = np.array([np.sqrt(np.mean(narr[k * hop:(k + 1) * hop] ** 2) + 1e-9) for k in range(nfr)])
    rms = np.clip(rms / (np.percentile(rms[rms > 0.005], 90) if np.any(rms > 0.005) else 1), 0, 1.2)

    # avatar: one fal job per episode, on the full narration track (silences included)
    if "--avatar-test" in args:
        models = opt("--models", "flashtalk,kling,sync3").split(",")
        avatar_test(ep, timeline, narr, models, float(opt("--avatar-test", "10")), spend)
        return
    reader = None
    model = opt("--avatar", os.environ.get("AVATAR_MODEL") or ep.get("avatar_model"))
    if model and model != "none":
        img = handler_image()
        if not img:
            print("  avatar: handler.png not found, using the placeholder box")
        else:
            wav = os.path.join(BUILD, "handler_voice.wav")
            write_wav(wav, narr[: int(total * SR)])
            clip = avatar_clip(model, img, wav, spend)
            if clip:
                reader = AvatarReader(clip, AV_W, AV_H)
    if "--avatar-only" in args:
        print("avatar step done (--avatar-only), skipping the video build")
        return
    static = static_layer(ep, live_avatar=reader is not None)
    box_overlay = avatar_box_overlay() if reader else None
    box_mask = Image.new("L", (AV_W, AV_H), 0)
    ImageDraw.Draw(box_mask).rounded_rectangle([0, 0, AV_W - 1, AV_H - 1], 26, fill=255)
    files = []
    for si, (sc, tl) in enumerate(zip(scenes, timeline)):
        photo = load_photo(si, sc)
        nf = int(round(tl["dur"] * FPS))
        z0, z1 = sc.get("zoom", [1.0, 1.06])
        (px0, py0), (px1, py1) = sc.get("pan", [[0.5, 0.5], [0.5, 0.5]])
        lab = label_img(sc["label"]) if sc.get("label") else None
        # captions
        chunks, bounds = chunk_bounds(sc, tl)
        cap_imgs = [caption_img(c) for c in chunks]
        # overlays -> absolute times within scene
        ovs = []
        for ov in sc.get("overlays", []):
            at = tl["lead"] + ov.get("at", 0.0)
            if ov.get("after_say"):
                at = tl["lead"] + tl["vdur"] + ov.get("at", 0.0)
            if ov.get("at_word"):
                at = word_time(sc, tl, ov["at_word"])
            o = dict(ov, t=max(0.0, at))
            if ov["type"] == "title":
                o["img"] = title_img(ep)
            elif ov["type"] == "stamp":
                o["img"] = stamp_img(ov["text"])
            elif ov["type"] == "bignum":
                o["img"] = bignum_img(ov["text"], ov["sub"])
            elif ov["type"] == "codecard":
                o["img"] = codecard_img(ov["title"], ov["code"], ov["dial"])
            elif ov["type"] == "pause":
                o["img"] = pause_img(ov["text"])
            elif ov["type"] == "outro":
                o["img"] = outro_img(ov["head"], ov["body"], ov["next"])
            elif ov["type"] == "note":
                o["n"] = sum(len(x) for x in ov["lines"]) + len(ov["sign"])
                o["cache"] = {}
            ovs.append(o)
            # sound effects
            base = tl["start"] + o["t"]
            if ov.get("sfx") == "type":
                for c in range(o["n"]):
                    k0 = int((base + 0.3 + c * 0.055) * SR)
                    s = sfx("click")
                    fx[k0:k0 + len(s)] += s * 0.8
            elif ov.get("sfx"):
                s = sfx(ov["sfx"])
                k0 = int(base * SR)
                fx[k0:k0 + len(s)] += s

        out = os.path.join(BUILD, f"scene{si + 1:02d}.mp4")
        tmp = os.path.join(BUILD, f"scene{si + 1:02d}.tmp.mp4")
        preview = os.environ.get("PREVIEW")
        todo = range(nf)
        if preview:
            todo = sorted({min(nf - 1, int(float(x) * nf)) for x in preview.split(",")})
        proc = None if preview else subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18",
                                 "-preset", "veryfast", "-pix_fmt", "yuv420p", "-g", "60", tmp],
                                stdin=subprocess.PIPE)
        fade_out = sc.get("fade_out", 0)
        for f in todo:
            t = f / FPS
            p = ease(f / max(1, nf - 1))
            z = z0 + (z1 - z0) * p
            cxn, cyn = px0 + (px1 - px0) * p, py0 + (py1 - py0) * p
            sw, shh = PHOTO_SRC[0] / z, PHOTO_SRC[1] / z
            cx = min(max(cxn * photo.width, sw / 2), photo.width - sw / 2)
            cy = min(max(cyn * photo.height, shh / 2), photo.height - shh / 2)
            fr = photo.resize((W, H), Image.BILINEAR, box=(cx - sw / 2, cy - shh / 2, cx + sw / 2, cy + shh / 2))
            fr = fr.convert("RGBA")
            fr.alpha_composite(static)
            if reader is not None and AV_UNDER:  # big host window: titles, notes and captions go on top of it
                af = reader.read(int((tl["start"] + t) * FPS))
                if af is not None:
                    fr.paste(af, (AV_X, AV_Y), box_mask)
                fr.alpha_composite(box_overlay)
            if lab is not None:
                pl = ease((t - 0.25) / 0.35)
                if pl > 0:
                    x = int(-lab.width + (48 + lab.width) * pl)
                    fr.alpha_composite(lab, (x, 170))
            for o in ovs:
                dt = t - o["t"]
                if dt < 0:
                    continue
                ty = o["type"]
                if ty == "title":
                    a = ease(dt / 0.5)
                    paste(fr, o["img"], W / 2, TITLE_Y - 30 * (1 - a), 1.0, a)
                elif ty == "stamp":
                    s, a = stamp_anim(dt)
                    paste(fr, o["img"], W / 2 + 200, STAMP_Y, s, a)
                elif ty == "bignum":
                    s, a = stamp_anim(dt)
                    paste(fr, o["img"], W / 2, 650, s, a)
                elif ty == "codecard":
                    a = ease(dt / 0.4)
                    paste(fr, o["img"], W / 2 + (1 - a) * 700, 640)
                elif ty == "pause":
                    blink = 1.0 if int(dt * 2) % 2 == 0 else 0.35
                    paste(fr, o["img"], W / 2, 1110, 1.0, ease(dt / 0.25) * blink)
                elif ty == "outro":
                    a = ease(dt / 0.5)
                    paste(fr, o["img"], W / 2, 640 + 30 * (1 - a), 1.0, a)
                elif ty == "note":
                    n = int(max(0, dt - 0.3) / 0.055)
                    n = min(n, o["n"])
                    if n not in o["cache"]:
                        o["cache"][n] = note_img(o["lines"], o["sign"], n)
                    a = ease(dt / 0.3)
                    paste(fr, o["cache"][n], W / 2, 640, 1.0 + 0.08 * (1 - a), a)
            # captions
            for ci in range(len(chunks)):
                if bounds[ci] <= t < bounds[ci + 1] + (0.15 if ci == len(chunks) - 1 else 0):
                    im = cap_imgs[ci]
                    fr.alpha_composite(im, (int(CAP_CX - im.width / 2), CAP_TOP))
                    break
            # avatar (live clip) or placeholder talk bars
            gfr = int((tl["start"] + t) * FPS)
            if reader is not None and not AV_UNDER:
                af = reader.read(gfr)
                if af is not None:
                    fr.paste(af, (AV_X, AV_Y), box_mask)
                fr.alpha_composite(box_overlay)
            lvl = float(rms[min(gfr, len(rms) - 1)]) if reader is None else 0.0
            d = ImageDraw.Draw(fr)
            nb, bw, gap = 9, 16, 9
            bx = AV_X + AV_S / 2 - (nb * bw + (nb - 1) * gap) / 2
            for b in (range(nb) if reader is None and AV_W == AV_H else []):
                hgt = 6 + lvl * 52 * (0.55 + 0.45 * abs(math.sin(gfr * 0.9 + b * 1.7)))
                x0 = bx + b * (bw + gap)
                d.rounded_rectangle([x0, AV_Y + AV_S - 48 - hgt, x0 + bw, AV_Y + AV_S - 48], 4, fill=GOLD)
            # fades
            fade = 1.0
            if f < 6 and si > 0:
                fade = 0.35 + 0.65 * f / 6
            if si == 0 and f < 12:
                fade = f / 12
            if fade_out and t > tl["dur"] - fade_out:
                fade = min(fade, max(0.0, (tl["dur"] - t) / fade_out))
            rgb = fr.convert("RGB")
            if fade < 0.999:
                rgb = Image.blend(Image.new("RGB", (W, H), (0, 0, 0)), rgb, fade)
            if preview:
                rgb.save(os.path.join(BUILD, f"preview_s{si + 1:02d}_f{f:04d}.png"))
                continue
            proc.stdin.write(rgb.tobytes())
        if preview:
            continue
        proc.stdin.close()
        if proc.wait() != 0:
            sys.exit(f"ffmpeg failed on scene {si + 1}")
        os.replace(tmp, out)
        files.append(out)
        print(f"scene {si + 1}/{len(scenes)} done ({tl['dur']:.1f}s)")

    if reader is not None:
        reader.p.stdout.close()
        reader.p.kill()
    if os.environ.get("PREVIEW"):
        print("preview frames written to build/")
        return

    # 2. join video
    lst = os.path.join(BUILD, "scenes.txt")
    with open(lst, "w") as fh:
        for p in files:
            fh.write(f"file '{os.path.basename(p)}'\n")
    vid = os.path.join(BUILD, "video_only.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)

    # 3. mix audio: narration + effects + ducked music
    vlen = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", vid],
                                capture_output=True, text=True).stdout)
    n = int(vlen * SR)
    narr, fx = narr[:n], fx[:n]
    mus = music(vlen)[:n]
    env = np.abs(narr)
    env = np.convolve(env, np.ones(SR // 8) / (SR // 8), "same")
    duck = 1.0 - 0.6 * np.clip(env / 0.03, 0, 1)
    mix = narr * 1.0 + fx * 0.5 + mus * 0.16 * duck
    fo = int(1.0 * SR)
    mix[-fo:] *= np.linspace(1, 0, fo)
    mix = mix / max(1e-6, np.max(np.abs(mix))) * 0.89
    wav = os.path.join(BUILD, "mix.wav")
    with wave.open(wav, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes((mix * 32767).astype(np.int16).tobytes())
    out = os.path.join(ROOT, ep["output"])
    tmp = os.path.join(BUILD, "final.tmp.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-ac", "2",
                    "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", tmp], check=True)
    shutil.copyfile(tmp, out)

    # 4. captions file + timing sheet for the avatar tool / Camtasia
    def ts(x):
        h_, r = divmod(x, 3600)
        m_, s_ = divmod(r, 60)
        return f"{int(h_):02d}:{int(m_):02d}:{int(s_):02d},{int((s_ % 1) * 1000):03d}"
    with open(out[:-4] + ".srt", "w", encoding="utf-8") as fh, \
            open(out[:-4] + "_script.txt", "w", encoding="utf-8") as sh:
        k = 1
        sh.write(f"SECRET CODE SOCIETY - {FILE_LABEL} {ep['case']}: {ep['title']}\n\n")
        for si, (sc, tl) in enumerate(zip(scenes, timeline)):
            chunks, b = chunk_bounds(sc, tl)
            b = b + tl["start"]
            for ci, c in enumerate(chunks):
                fh.write(f"{k}\n{ts(b[ci])} --> {ts(b[ci + 1])}\n{' '.join(c).replace('*', '')}\n\n")
                k += 1
            sh.write(f"[{ts(tl['start'])[:-4]}] SCENE {si + 1} - photo: {sc['photo']}\n")
            sh.write(f"{HOST_NAME}: {sc['say']}\n\n")
    print("done:", out)


if __name__ == "__main__":
    main()
