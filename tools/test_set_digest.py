"""Tests for tools/set_digest.py: the worked example, path order (not line order), and refusals. Stdlib only.
Run from the kit's root folder: python3 tools/test_set_digest.py"""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from set_digest import set_digest  # noqa: E402

files = {"b.txt": b"alpha\n", "a/z.txt": b"beta\n"}
assert set_digest(files) == "f966da866185e91762f2847da0d9d36f6b320da6461544fade2c487557fc5b90"
# The same digest whatever order the files are given in.
assert set_digest(dict(reversed(list(files.items())))) == set_digest(files)
# Sorting whole lines (hash first) gives a different value, so the recipe's "by path" matters on this input.
lines = [f"{hashlib.sha256(d).hexdigest()}\t{p}\n" for p, d in files.items()]
assert hashlib.sha256("".join(sorted(lines)).encode()).hexdigest() != set_digest(files)
# Byte-wise path order: "B" (0x42) sorts before "a" (0x61), unlike a case-folding locale order.
two = {"a.txt": b"x", "B.txt": b"y"}
expect = "".join(f"{hashlib.sha256(two[p]).hexdigest()}\t{p}\n" for p in ("B.txt", "a.txt"))
assert set_digest(two) == hashlib.sha256(expect.encode()).hexdigest()
for bad in ({"./a": b""}, {"a\\b": b""}):
    try:
        set_digest(bad)
        raise AssertionError(bad)
    except ValueError:
        pass
for bad in ({"a\tb": b""}, {"a\nb": b""}, {"a\rb": b""}):
    try:
        set_digest(bad)
        raise AssertionError(bad)
    except ValueError:
        pass

# The worked example as it reads in the source file (not the evaluated docstring) gives the published digest.
import ast, contextlib, io, os, tempfile  # noqa: E401,E402
import set_digest as sd  # noqa: E402
src = (Path(__file__).resolve().parent / "set_digest.py").read_text(encoding="utf-8")
line = next(l.strip() for l in src.splitlines() if l.strip().startswith("set_digest({\"b.txt\""))
expr = line[len("set_digest("):-1]
assert set_digest(ast.literal_eval(expr)) == "f966da866185e91762f2847da0d9d36f6b320da6461544fade2c487557fc5b90", line


def cli(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = sd.main(args)
    return code, out.getvalue().strip(), err.getvalue()


# Folder mode: links are not members (the sign-off review's case: real = b"x" and link -> real), nor .git folders
# nor submodules.
with tempfile.TemporaryDirectory() as td:
    root = Path(td) / "t"
    root.mkdir()
    (root / "real").write_bytes(b"x")
    os.symlink("real", root / "link")
    code, out, err = cli([str(root)])
    assert code == 0 and out == "8f4c7e86b80efb321f90405770942c45242c23658921fde3c8420f9f28f01aac", (out, err)
    assert out == set_digest({"real": b"x"}) and "symbolic link: link" in err
    (root / "d").mkdir()
    (root / "d" / "f").write_bytes(b"y")
    os.symlink("d", root / "dlink")
    (root / ".git").mkdir()
    (root / ".git" / "HEAD").write_bytes(b"z")
    (root / "sub" / ".git").mkdir(parents=True)
    (root / "sub" / "g").write_bytes(b"w")
    code, out, err = cli([str(root)])
    assert code == 0 and out == set_digest({"real": b"x", "d/f": b"y"}), (out, err)
    assert "symbolic link: dlink" in err and "submodule: sub" in err
    (root / "bad\tname").write_bytes(b"v")
    code, out, err = cli([str(root)])
    assert code == 2 and out == ""
    for args in ([], [str(root), "--x"], [str(Path(td) / "missing")]):
        assert cli(args)[0] == 2, args

print("ok: worked example (evaluated and as copied from the source), input order, path sort not line sort, "
      "byte-wise order, path refusals (./, backslash, tab, newline, carriage return), links and submodules not "
      "members, bad command lines")
