"""Write the version string and the cross-links from release.json into the kit README and the dataset card, between the
markers <!-- release:begin --> and <!-- release:end -->. Both take their block from this one file, so they cannot drift
apart. Stdlib only. Written for this kit (NOT AS-RUN). It assumes exactly one release block per file; a file with two
or more is not rejected in 1.0.0 (listed for 1.1 in CHANGELOG.md). Run from the kit's root folder:

    python3 tools/render_release.py README.md ../memory-on-file-ground-results/README.md
    python3 tools/render_release.py --check README.md ../memory-on-file-ground-results/README.md   # exit 1 if stale

The dataset card also names the kit commit it goes with (a "Scoring kit commit" line). The kit's own README cannot carry
that line (the sha is of the commit that contains the README), so:
  * a file inside the kit never gets the line, and --kit-commit is refused for it;
  * a file outside the kit (the card) keeps the commit it already names, unless --kit-commit <sha> is given to set it;
    a card with no commit line and no --kit-commit is an error, never silently written without one;
  * when the kit folder is a git checkout, the card's commit must equal the kit's HEAD commit, or the run fails
    (exit 3), so the card cannot name a stale commit. Outside a git checkout (an extracted archive) this comparison is
    not possible and the script says so.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
BEGIN, END = "<!-- release:begin -->", "<!-- release:end -->"
PAT = re.compile(re.escape(BEGIN) + ".*?" + re.escape(END), re.S)
COMMIT_LINE = re.compile(r"^- \*\*Scoring kit commit:\*\* `([0-9a-f]{40})`$", re.M)


def block(r: dict, kit_commit: str = "") -> str:
    m = r["meme"]
    return "\n".join([
        BEGIN,
        f"- **Release version:** `{r['version']}` ({r['status']})",
        f"- **Scoring kit:** {r['kit_repository']}",
        *([f"- **Scoring kit commit:** `{kit_commit}`"] if kit_commit else []),
        f"- **Dataset (per-question ids, verdicts, answer hashes):** {r['dataset_repository']}",
        f"- **Replication note:** {r['replication_note']}",
        f"- **Release archive sha256:** {r['release_archive_sha256_location']}",
        f"- **MEME paper:** {', '.join(m['authors'])}. arXiv:{m['arxiv']} {m['arxiv_version']}, {m['arxiv_url']}",
        f"- **MEME dataset:** {m['hf_dataset']} at revision `{m['hf_revision']}`; episode file `{m['episode_file']}`, "
        f"sha256 `{m['episode_file_sha256']}` ({m['dataset_license']})",
        f"- **MEME code:** {m['code_repository']} at commit `{m['code_commit']}` ({m['code_license']})",
        END,
    ])


def kit_head():
    """The kit's HEAD commit, only if the kit folder is itself the root of a git checkout (an extracted archive inside
    some other repository must not pick up that repository's HEAD)."""
    try:
        top = subprocess.run(["git", "-C", str(KIT), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
        if top.returncode != 0 or Path(top.stdout.strip()).resolve() != KIT:
            return None
        out = subprocess.run(["git", "-C", str(KIT), "rev-parse", "HEAD"], capture_output=True, text=True)
    except OSError:
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def main(argv) -> int:
    check = "--check" in argv
    argv = [a for a in argv if a != "--check"]
    given = ""
    if "--kit-commit" in argv:
        i = argv.index("--kit-commit")
        given = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
        if not re.fullmatch(r"[0-9a-f]{40}", given):
            print(f"--kit-commit: not a 40-character lower-case sha: {given!r}", file=sys.stderr)
            return 2
    if not argv:
        print("no files given", file=sys.stderr)
        return 2
    r = json.loads((KIT / "release.json").read_text(encoding="utf-8"))
    head = kit_head()
    stale = 0
    for f in argv:
        p = Path(f)
        t = p.read_text(encoding="utf-8")
        old = PAT.search(t)
        if not old:
            print(f"{f}: no release markers", file=sys.stderr)
            return 2
        inside_kit = KIT in p.resolve().parents
        if inside_kit:
            if given:
                print(f"{f}: is inside the kit, which never carries its own commit; --kit-commit refused",
                      file=sys.stderr)
                return 2
            commit = ""
        else:
            m = COMMIT_LINE.search(old.group(0))
            commit = given or (m.group(1) if m else "")
            if not commit:
                print(f"{f}: names no kit commit; give --kit-commit <sha>", file=sys.stderr)
                return 2
            if head is None:
                print(f"{f}: kit folder is not a git checkout; the card's kit commit {commit} was not compared "
                      f"with a HEAD commit", file=sys.stderr)
            elif commit != head:
                print(f"{f}: names kit commit {commit}, but the kit's HEAD is {head}", file=sys.stderr)
                return 3
        new = PAT.sub(lambda _: block(r, commit), t)
        if new != t:
            stale += 1
            if not check:
                p.write_text(new, encoding="utf-8")
        print(f"{f}: {'stale' if new != t and check else 'ok'}")
    return 1 if (check and stale) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
