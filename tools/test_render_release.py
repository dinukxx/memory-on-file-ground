"""Tests for tools/render_release.py on temporary copies. Stdlib only.
Run from the kit's root folder: python3 tools/test_render_release.py"""
import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import render_release as rr  # noqa: E402

KIT = HERE.parent
CARD_LINE = re.compile(r"^- \*\*Scoring kit commit:\*\* `([0-9a-f]{40})`$", re.M)


def run(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = rr.main(args)
    return code, out.getvalue(), err.getvalue()


head = rr.kit_head()
commit = head or "0" * 40
r = __import__("json").loads((KIT / "release.json").read_text(encoding="utf-8"))
card_text = f"# card\n\n{rr.block(r, commit)}\n\nbody\n"

with tempfile.TemporaryDirectory() as td:
    card = Path(td) / "README.md"
    card.write_text(card_text)
    # 1. The documented check on the kit README and a current card passes, and keeps the card's commit line.
    code, out, err = run(["--check", str(KIT / "README.md"), str(card)])
    assert code == 0 and out.count(": ok") == 2, (code, out, err)
    # 2. The documented write leaves a current card byte-identical (the commit line is kept, not stripped).
    code, _, _ = run([str(card)])
    assert code == 0 and card.read_text() == card_text and CARD_LINE.search(card.read_text())
    # 3. --kit-commit is refused for a file inside the kit.
    code, _, err = run(["--check", "--kit-commit", commit, str(KIT / "README.md")])
    assert code == 2 and "refused" in err
    # 4. A card that names no commit, with no --kit-commit, is an error, not silently written without one.
    bare = Path(td) / "bare.md"
    bare.write_text(f"# card\n\n{rr.block(r)}\n")
    code, _, err = run([str(bare)])
    assert code == 2 and "names no kit commit" in err and not CARD_LINE.search(bare.read_text())
    # 5. A malformed --kit-commit is refused.
    code, _, err = run(["--kit-commit", "5af7757c", str(card)])
    assert code == 2
    # 6. In a git checkout, a card naming a commit other than HEAD fails (exit 3) and is not written.
    if head:
        other = "f" * 40 if head != "f" * 40 else "e" * 40
        stale = Path(td) / "stale.md"
        stale.write_text(f"# card\n\n{rr.block(r, other)}\n")
        before = stale.read_text()
        code, _, err = run([str(stale)])
        assert code == 3 and "HEAD" in err and stale.read_text() == before
        code, _, err = run(["--kit-commit", other, str(card)])
        assert code == 3
        print("(git checkout: HEAD comparison tested)")
    else:
        print("(not a git checkout: the HEAD comparison is not testable here)")

print("ok: documented check and write keep the card's commit; kit README refuses --kit-commit; missing or malformed "
      "commit refused; stale commit refused")
