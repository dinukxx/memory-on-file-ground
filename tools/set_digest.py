r"""The set digest used in WITHHELD.md, as a function. Stdlib only. Written for this kit (NOT AS-RUN).

    set_digest({path: file_bytes, ...}) -> lower-case hex sha256

Recipe: for each file, one line  <sha256 of the file's bytes, lower-case hex> TAB <path> LF, UTF-8, where the path is
as stored in the repository (forward slashes, no leading "./"). The lines are sorted byte-wise by the path's UTF-8
bytes (not by the whole line, not by locale) and joined with nothing between them; the digest is the sha256 of that.
Git's SHA-1 blob ids are not used anywhere in it.
Path domain: a path may not contain a tab, a newline or a carriage return (the line format could not then be split
unambiguously); such a path is refused, never escaped. No path in the withheld sets contains one.

Members are files (git blobs) only. In folder mode, from the kit's root folder:
    python3 tools/set_digest.py FOLDER
every regular file under FOLDER is a member, named by its path relative to FOLDER. Symbolic links (to files or to
folders) are not members and are not followed; a folder named .git is skipped, and so is any folder holding its own
.git (a submodule): submodules are not members. Skipped links and submodules are listed on stderr. To reproduce a
repository's set, run it on a clean export of the commit (for example `git archive`), not a working tree that may hold
untracked or ignored files.

Worked example, with invented files (also run by tools/test_set_digest.py). This docstring is a raw string, so the
expression below can be copied from the source as it reads; b"alpha\n" is six bytes, a-l-p-h-a and one newline:
    set_digest({"b.txt": b"alpha\n", "a/z.txt": b"beta\n"})
    sha256(b"beta\n")  = f2c82decdd7181cf98945929a62598db7e6b477e11f6e0eb0ae97020eff151ad
    sha256(b"alpha\n") = b6a98d9ce9a2d9149288fa3df42d377c3e42737afdcdaf714e33c0a100b51060
    lines, sorted by path: "f2c82d...51ad\ta/z.txt\n" then "b6a98d...1060\tb.txt\n"
    set digest = f966da866185e91762f2847da0d9d36f6b320da6461544fade2c487557fc5b90
    (Sorting the whole lines instead would put b.txt first, because b6 < f2, and give a different digest.)
"""
import hashlib
import os
import sys
from pathlib import Path


def set_digest(files: dict) -> str:
    lines = []
    for path, data in files.items():
        if path.startswith("./") or "\\" in path:
            raise ValueError(f"path must be repository-relative with forward slashes: {path!r}")
        if any(c in path for c in "\t\n\r"):
            raise ValueError(f"path contains a tab, newline or carriage return, outside the recipe's domain: {path!r}")
        lines.append((path.encode("utf-8"), f"{hashlib.sha256(data).hexdigest()}\t{path}\n".encode("utf-8")))
    paths = [p for p, _ in lines]
    if len(set(paths)) != len(paths):
        raise ValueError("a path appears twice")
    lines.sort(key=lambda x: x[0])
    return hashlib.sha256(b"".join(line for _, line in lines)).hexdigest()


def folder_files(root: Path, skipped: list) -> dict:
    """{relative posix path: bytes} for every regular file under root; links, .git and submodules are skipped."""
    files = {}
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        here = Path(dirpath)
        keep = []
        for d in sorted(dirnames):
            full = here / d
            if full.is_symlink():
                skipped.append(f"symbolic link: {full.relative_to(root).as_posix()}")
            elif d == ".git":
                pass
            elif (full / ".git").exists():
                skipped.append(f"submodule: {full.relative_to(root).as_posix()}")
            else:
                keep.append(d)
        dirnames[:] = keep
        for f in sorted(filenames):
            full = here / f
            rel = full.relative_to(root).as_posix()
            if full.is_symlink():
                skipped.append(f"symbolic link: {rel}")
            elif full.is_file():
                files[rel] = full.read_bytes()
    return files


def main(argv) -> int:
    if len(argv) != 1 or argv[0].startswith("-") or not Path(argv[0]).is_dir():
        print("usage: python3 tools/set_digest.py FOLDER   (an existing folder)", file=sys.stderr)
        return 2
    root = Path(argv[0])
    skipped = []
    try:
        files = folder_files(root, skipped)
        digest = set_digest(files) if files else None
    except ValueError as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    for line in skipped:
        print(f"not a member, skipped: {line}", file=sys.stderr)
    if not files:
        print(f"{root}: no files", file=sys.stderr)
        return 2
    print(digest)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
