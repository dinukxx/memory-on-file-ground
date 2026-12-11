"""Download MEME's episode file from the authors' own Hugging Face dataset and verify it. Stdlib only.

    python3 fetch/fetch_episodes.py OUT_DIR            # writes OUT_DIR/meme_filler32k.json, only if the sha256 matches

The file is fetched at a pinned dataset revision and checked against the sha256 recorded for the copy our runs used.
On any mismatch nothing is written to the final name and the script exits non-zero. This kit ships no episode text.
"""
import argparse
import hashlib
import os
import sys
import tempfile
import urllib.request

REVISION = "7d02962893e7274cd76405b537516ecb824dfc9f"
URL = f"https://huggingface.co/datasets/meme-benchmark/MEME/resolve/{REVISION}/meme_filler32k.json"
SHA256 = "b3c910f4a00848fa4a4dba5b088208114627dc5a94c457c2888fd98b6b5087a8"
NAME = "meme_filler32k.json"


class Refused(Exception):
    pass


def verify_bytes(data: bytes, expected: str = SHA256) -> str:
    got = hashlib.sha256(data).hexdigest()
    if got != expected:
        raise Refused(f"sha256 mismatch: got {got}, expected {expected}; refused")
    return got


def fetch(out_dir: str, url: str = URL, expected: str = SHA256, timeout: float = 120.0) -> str:
    os.makedirs(out_dir, exist_ok=True)
    final = os.path.join(out_dir, NAME)
    req = urllib.request.Request(url, headers={"User-Agent": "memory-on-file-ground-fetch/1"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        data = r.read()
    verify_bytes(data, expected)                       # raises before anything is written
    fd, tmp = tempfile.mkstemp(dir=out_dir, prefix=".part-")
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(tmp, final)
    return final


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out_dir")
    ap.add_argument("--url", default=URL, help="override only to test (e.g. a file:// URL)")
    a = ap.parse_args(argv)
    try:
        path = fetch(a.out_dir, a.url)
    except Refused as ex:
        print(str(ex), file=sys.stderr)
        return 3
    print(f"ok {path} sha256 {SHA256}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
