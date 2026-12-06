"""Keeper Vault: Keeper numbers and the locked bonus-file list.

Each Starter Kit gets a unique Keeper number like OWL-4821. The site only ever
sees a hash of each number plus a copy of the bonus-file list encrypted with
that number, so the unlisted video IDs can't be read from the page source
without a real number. (It keeps kids honest; it isn't bank-grade security.)

The plain list of numbers is PRIVATE. It is written to private/ (git-ignored)
and must never be committed, because the repo is public.

Usage, from the repo root:
  python tools/make_vault.py new 200        # make 200 more Keeper numbers
  python tools/make_vault.py build          # rebuild site/vault/vault.json
Edit VAULT_FILES below when a Keeper-Only video is uploaded (paste its ID), then run build.
"""
import base64, csv, hashlib, json, os, secrets, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODES = os.path.join(ROOT, "private", "keeper_numbers.csv")
OUT = os.path.join(ROOT, "site", "vault", "vault.json")
ITER = 150000

# Short, kid-friendly words with no look-alike letters, plus 4 digits.
WORDS = ["OWL", "FOX", "ELK", "BEE", "MAP", "KEY", "INK", "OAK", "SUN", "GEM",
         "ANT", "BAT", "CUB", "DEN", "JAY", "KIT", "RAM", "YAK", "ZAP", "VAN"]

# The bonus files every Keeper number unlocks. "vid" is the YouTube video ID
# (upload as Unlisted). Leave it empty until the video exists.
VAULT_FILES = [
    {"title": "Keeper-Only File 01: The Decoder's Secret History", "host": "Handler",
     "vid": "", "answer": "CIRCLE"},
    {"title": "Keeper-Only File 02: The Friend's Card", "host": "Handler",
     "vid": "", "answer": "ATTIC"},
    {"title": "Keeper-Only File 03: The Handwriting", "host": "Handler",
     "vid": "", "answer": "LETTERS"},
    {"title": "Keeper-Only File 04: A Friend's Warning", "host": "Handler",
     "vid": "", "answer": "KEEPER"},
]


def norm(code):
    return "".join(ch for ch in code.upper() if ch.isalnum())


def code_id(code):
    return hashlib.sha256(("scs-vault:" + norm(code)).encode()).hexdigest()[:20]


def answer_hash(word):  # same scheme as site/js/checker.js
    return hashlib.sha256(("scs:" + word).encode()).hexdigest()[:16]


def load_codes():
    if not os.path.exists(CODES):
        return []
    with open(CODES, newline="") as f:
        return list(csv.DictReader(f))


def new_codes(n):
    rows = load_codes()
    have = {r["keeper_number"] for r in rows}
    start = len(rows)
    while len(rows) < start + n:
        c = f"{secrets.choice(WORDS)}-{secrets.randbelow(9000) + 1000}"
        if c not in have:
            have.add(c)
            rows.append({"kit": f"{len(rows) + 1:03d}", "keeper_number": c})
    os.makedirs(os.path.dirname(CODES), exist_ok=True)
    with open(CODES, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["kit", "keeper_number"])
        w.writeheader()
        w.writerows(rows)
    print(f"{n} new Keeper numbers; {len(rows)} total in {CODES}")


def seal(code, payload):
    cid = code_id(code)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=cid.encode(), iterations=ITER).derive(norm(code).encode())
    iv = secrets.token_bytes(12)
    ct = AESGCM(key).encrypt(iv, json.dumps(payload).encode(), None)
    return cid, base64.b64encode(iv + ct).decode()


def build():
    rows = load_codes()
    if not rows:
        sys.exit("No Keeper numbers yet. Run: python tools/make_vault.py new 200")
    payload = {"files": [{"title": f["title"], "host": f["host"], "vid": f["vid"],
                          "check": answer_hash(f["answer"])} for f in VAULT_FILES]}
    entries = dict(seal(r["keeper_number"], payload) for r in rows)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump({"iter": ITER, "entries": entries}, f, separators=(",", ":"))
    print(f"vault.json written with {len(entries)} Keeper numbers")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "new":
        new_codes(int(sys.argv[2]))
    elif len(sys.argv) >= 2 and sys.argv[1] == "build":
        build()
    else:
        print(__doc__)
