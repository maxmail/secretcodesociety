"""Generate every spoken line of an episode as its own ElevenLabs audio clip.

Usage, from the repo root (the folder with .env and build_episode.py):
  python tools/make_voice_lines.py cipher/file00/file00_lines.json

Reads ELEVENLABS_API_KEY from .env, like build_episode.py. Each line becomes
  <lines file folder>/audio/voice/<line id>.mp3   the clip
  <lines file folder>/audio/voice/<line id>.json  word timing (for captions)
Clips that already exist are skipped, so a re-run only pays for new or
changed lines. Delete a clip to make it again (for example, after editing
its text or picking a better take). Lines marked "on_camera" are the clips to
feed InfiniteTalk for the Analyst avatar.
Uses only the Python standard library.
"""
import base64, json, os, sys, urllib.error, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_env():
    path = os.path.join(ROOT, ".env")
    if not os.path.exists(path):
        return
    for line in open(path, encoding="utf-8"):
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        v = v.strip().strip('"').strip("'")
        if v:
            os.environ.setdefault(k.strip(), v)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    load_env()
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    if not key:
        sys.exit("No ELEVENLABS_API_KEY in .env. Add it, then run this again.")
    spec_path = os.path.abspath(sys.argv[1])
    spec = json.load(open(spec_path, encoding="utf-8"))
    out = os.path.join(os.path.dirname(spec_path), "audio", "voice")
    os.makedirs(out, exist_ok=True)
    made = skipped = 0
    for ln in spec["lines"]:
        voice = spec["voices"][ln["speaker"]]
        mp3 = os.path.join(out, ln["id"] + ".mp3")
        if os.path.exists(mp3):
            skipped += 1
            continue
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice}/with-timestamps?output_format=mp3_44100_128"
        body = json.dumps({"text": ln["text"], "model_id": spec.get("model", "eleven_multilingual_v2"),
                           "voice_settings": spec.get("settings", {})}).encode()
        req = urllib.request.Request(url, data=body, method="POST", headers={
            "xi-api-key": key, "Content-Type": "application/json", "Accept": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                res = json.loads(r.read())
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            sys.exit(f"ElevenLabs error {e.code} on {ln['id']}: {msg}\n"
                     "(401 = check the key in .env; a voice error = check the voice IDs in the lines file)")
        with open(mp3, "wb") as fh:
            fh.write(base64.b64decode(res["audio_base64"]))
        with open(os.path.join(out, ln["id"] + ".json"), "w", encoding="utf-8") as fh:
            json.dump(res.get("alignment") or {}, fh)
        tag = f"  <- {ln['on_camera']} (InfiniteTalk)" if ln.get("on_camera") else ""
        print(f"made {ln['id']}.mp3{tag}")
        made += 1
    print(f"\nDone: {made} made, {skipped} already there. Clips are in {out}")


if __name__ == "__main__":
    main()
