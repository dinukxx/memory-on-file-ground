"""Tamper test for fetch_episodes.py. Uses no episode text: the payload is invented bytes served from a file:// URL.

    python3 fetch/test_fetch_tamper.py
"""
import hashlib
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fetch_episodes as F  # noqa: E402


def main() -> int:
    payload = b'{"invented": "test payload, not episode text", "n": [1, 2, 3]}\n'
    good = hashlib.sha256(payload).hexdigest()
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "src.json")
        with open(src, "wb") as f:
            f.write(payload)
        url = "file://" + src
        out = os.path.join(d, "out")
        # 1. intact bytes with their own sha256 -> accepted
        p = F.fetch(out, url, expected=good)
        assert open(p, "rb").read() == payload
        os.remove(p)
        # 2. one flipped byte -> refused, nothing written
        bad = bytearray(payload)
        bad[10] ^= 0x01
        with open(src, "wb") as f:
            f.write(bytes(bad))
        try:
            F.fetch(out, url, expected=good)
        except F.Refused:
            pass
        else:
            raise AssertionError("a flipped byte was accepted")
        assert not os.path.exists(os.path.join(out, F.NAME)), "a refused download left a file"
        assert not [n for n in os.listdir(out) if n.startswith(".part-")], "a refused download left a part file"
    print("tamper test: PASS (intact accepted; one flipped byte refused; nothing written)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
