"""Recompute per-question answer hashes from run folders in the harness's own record format, and optionally compare
them with the published dataset. Stdlib only. Written for this kit (NOT AS-RUN).

HASH RECIPE (exact):
  answer_sha256 = sha256( UTF-8 bytes of A ), lower-case hex, where
  A = the answering call's final text (the CLI result envelope's `result` string) with Python's str.strip() applied
      (in the withheld run-side code); this is exactly the `answer` string stored in the record and given to the judge.
  * Trimming: str.strip() with no argument, i.e. leading and trailing characters for which str.isspace() is true
    (includes space, \\t, \\n, \\v, \\f, \\r, \\x1c-\\x1f, \\x85, \\xa0 and the other Unicode White_Space / bidi-whitespace
    characters). Applied once, by the harness, before the record is written. Not applied again here.
  * Unicode normalisation: NONE (not NFC, not NFKC). Bytes are hashed as the model returned them.
  * Newlines: NONE changed. Internal newlines are kept as they are (no CRLF conversion).
  * Case: unchanged. Pass the envelope's `result` string, not the envelope JSON, and do not parse the answer text.
  * A held or aborted question has no answer: its hash is null (never the hash of an empty string).

INPUT: a run folder holds records at RUN_FOLDER/<arm folder>/records/<episode_id>.json. Each record is a JSON object:
  {"episode_id": str,
   "arm": "system_a" | "md_flat" | "mdflat"          (the harness writes "mdflat" for md_flat; the private label of
                                                       system_a is accepted only when named with --system-a-label),
   "held": null or any true value, "aborted": null or any true value,
   "questions": {"before_questions": [question str, ...], "after_questions": [...]},
   "answers":   {"before_questions": [{"question": str, "answer": str}, ...], "after_questions": [...]}}
A minimal valid fixture: tools/fixtures/run/arm/records/ep_x.json with tools/fixtures/episodes.json (invented text).
An arm label that is none of these is an error (exit 2); it is never mapped to either arm.

Usage (from the kit's root folder):
  python3 tools/recompute_hashes.py --episodes meme_filler32k.json RUN_FOLDER... > hashes.jsonl
  python3 tools/recompute_hashes.py --episodes meme_filler32k.json \\
      --compare ../memory-on-file-ground-results/data/rows.jsonl --pass p1 RUN_FOLDER...

WHAT SUCCESS MEANS. Exit 0 from --compare means complete equality for that pass: the pass has rows in the dataset,
every one of them has a folder row with the same (arm, question_id) and the same hash (null for null), and no folder
row lacks a dataset row. A partial or different set prints its counts and exits 1. Exit 2 is an input error, never a
result: a folder that does not exist or holds no records, a --pass with no rows in the dataset, an unknown arm label,
a duplicated (arm, question_id) on either side, an episode id that appears twice in the episode file, or a record
that does not account for every question of its episode exactly once (an answered record in `answers`, a held or
aborted record in `questions`, each holding exactly the lists before_questions and after_questions). Exit 0 without
--compare means at least one row was printed and every record passed those checks.

question_id = <episode_id>:<before|after>:<index into that phase's `questions` list in the authors' file, 0-based>.
The episode file is read only to turn a question string into that index; nothing from it is printed.
Reruns are stochastic: a hash that does not match a rerun's answer is not a refutation of anything.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

PUBLIC = {"system_a": "system_a", "md_flat": "md_flat", "mdflat": "md_flat"}


class InputError(Exception):
    pass


def answer_sha256(answer: str) -> str:
    """The hash of an answer string exactly as given. Use it only for an answer that is ALREADY stripped (as our records
    store it). For a raw answering-call output use answer_sha256_from_raw, which applies the recipe's strip."""
    return hashlib.sha256(answer.encode("utf-8")).hexdigest()


def answer_sha256_from_raw(raw_output: str) -> str:
    """The hash of a raw answering-call output: the harness's strip, then the hash."""
    return answer_sha256(raw_output.strip())


def arm_label(record: dict, system_a_label: str = "") -> str:
    v = record.get("arm")
    if v in PUBLIC:
        return PUBLIC[v]
    if system_a_label and v == system_a_label:
        return "system_a"
    raise InputError(f"{record.get('episode_id')}: unknown arm label {v!r} (expected system_a, md_flat or mdflat, "
                     f"or the label named by --system-a-label)")


PHASE_KEYS = ("before_questions", "after_questions")


def load_episodes(path: Path) -> dict:
    """The episode file as {episode_id: episode}; a duplicated episode id is an input error, never last-one-wins."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise InputError(f"{path}: cannot be read as JSON ({e})")
    if not isinstance(data, list) or not data:
        raise InputError(f"{path}: expected a non-empty JSON list of episodes")
    out = {}
    for e in data:
        ep = e.get("episode_id") if isinstance(e, dict) else None
        if not isinstance(ep, str):
            raise InputError(f"{path}: an episode has no string episode_id")
        if ep in out:
            raise InputError(f"{path}: episode {ep!r} appears more than once")
        out[ep] = e
    return out


def question_index(episodes: dict, ep: str, phase: str, question: str) -> int:
    qs = episodes[ep][f"{phase}_questions"]["questions"]
    m = [i for i, q in enumerate(qs) if q["question"] == question]
    if len(m) != 1:
        raise InputError(f"{ep} {phase}: a question matches {len(m)} entries")
    return m[0]


def phase_lists(r: dict, field: str, where: str) -> dict:
    """r[field] must be an object with exactly the keys before_questions and after_questions, each a list."""
    v = r.get(field)
    if not isinstance(v, dict) or set(v) != set(PHASE_KEYS) or not all(isinstance(v[k], list) for k in PHASE_KEYS):
        got = sorted(v) if isinstance(v, dict) else v
        raise InputError(f"{where}: {field!r} must hold exactly the lists before_questions and after_questions "
                         f"(got {got!r})")
    return v


def record_rows(r, where: str, episodes: dict, system_a_label: str = ""):
    """The rows of one record. Every question of the episode, in both phases, must be accounted for exactly once:
    answered (an answered record) or listed (a held or aborted record). Anything else is an input error."""
    if not isinstance(r, dict) or not isinstance(r.get("episode_id"), str):
        raise InputError(f"{where}: not a record with a string episode_id")
    ep, arm = r["episode_id"], arm_label(r, system_a_label)
    if ep not in episodes:
        raise InputError(f"{where}: episode {ep!r} is not in the episode file")
    stopped = bool(r.get("held") or r.get("aborted"))
    status = "held" if r.get("held") else "aborted" if r.get("aborted") else "answered"
    lists = phase_lists(r, "questions" if stopped else "answers", where)
    out = []
    for ph in ("before", "after"):
        want = len(episodes[ep][f"{ph}_questions"]["questions"])
        idx = []
        for item in lists[f"{ph}_questions"]:
            if stopped:
                q, ans = item, None
            else:
                if not (isinstance(item, dict) and isinstance(item.get("question"), str)
                        and isinstance(item.get("answer"), str)):
                    raise InputError(f"{where}: each answer must be {{\"question\": str, \"answer\": str}}")
                q, ans = item["question"], item["answer"]
            if not isinstance(q, str):
                raise InputError(f"{where}: a {ph} question is not a string")
            i = question_index(episodes, ep, ph, q)
            idx.append(i)
            out.append({"arm": arm, "episode_id": ep, "question_id": f"{ep}:{ph}:{i}",
                        "answer_sha256": None if stopped else answer_sha256(ans), "status": status})
        if sorted(idx) != list(range(want)):
            raise InputError(f"{where}: {ph} questions cover indices {sorted(idx)}, but the episode has {want} "
                             f"(each must appear exactly once)")
    return out


def rows_of(folder: Path, episodes: dict, system_a_label: str = ""):
    if not folder.is_dir():
        raise InputError(f"{folder}: no such folder")
    paths = sorted(folder.glob("*/records/*.json"))
    if not paths:
        raise InputError(f"{folder}: holds no records (expected <arm folder>/records/<episode_id>.json)")
    for rec_path in paths:
        try:
            r = json.loads(rec_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            raise InputError(f"{rec_path}: not JSON ({e.msg})")
        yield from record_rows(r, str(rec_path), episodes, system_a_label)


def keyed(rows, side):
    out = {}
    for x in rows:
        k = (x["arm"], x["question_id"])
        if k in out:
            raise InputError(f"{side}: duplicated (arm, question_id) {k}")
        out[k] = x
    return out


def compare(got, dataset_rows, scoring_pass):
    sel = [d for d in dataset_rows if d["scoring_pass"] == scoring_pass]
    if not sel:
        passes = sorted({d["scoring_pass"] for d in dataset_rows})
        raise InputError(f"--pass {scoring_pass!r} has no rows in the dataset (it has: {', '.join(passes)})")
    ds, mine = keyed(sel, "dataset"), keyed(got, "folders")
    hashes_equal = sum(1 for k, d in ds.items() if k in mine and mine[k]["answer_sha256"] == d["answer_sha256"])
    differ = sum(1 for k, d in ds.items() if k in mine and mine[k]["answer_sha256"] != d["answer_sha256"])
    absent = sum(1 for k in ds if k not in mine)
    extra_keys = [k for k in mine if k not in ds]
    equal = hashes_equal == len(ds) and not extra_keys
    return equal, {"scoring_pass": scoring_pass, "dataset_rows": len(ds), "folder_rows": len(mine),
                   "hashes_equal": hashes_equal, "hash_differs": differ, "dataset_rows_not_in_folders": absent,
                   "folder_rows_not_in_dataset": len(extra_keys),
                   "extra_records(arm, episode)": sorted({(k[0], k[1].split(":")[0]) for k in extra_keys}),
                   "match_rate": f"{hashes_equal}/{len(ds)}", "complete_equality": equal}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="recompute answer hashes from run folders")
    ap.add_argument("folders", nargs="+")
    ap.add_argument("--episodes", required=True, help="meme_filler32k.json (fetch/fetch_episodes.py)")
    ap.add_argument("--compare", help="the dataset's rows (JSON Lines)")
    ap.add_argument("--pass", dest="scoring_pass", default="p1", help="dataset scoring_pass to compare against")
    ap.add_argument("--system-a-label", default="", help="the label system_a's records carry, if not 'system_a'")
    a = ap.parse_args(argv)
    try:
        episodes = load_episodes(Path(a.episodes))
        got = [x for f in a.folders for x in rows_of(Path(f), episodes, a.system_a_label)]
        if not got:
            raise InputError("the folders produced no rows")
        if not a.compare:
            keyed(got, "folders")
            for x in got:
                print(json.dumps(x, sort_keys=True))
            return 0
        rows = [json.loads(l) for l in Path(a.compare).read_text(encoding="utf-8").splitlines() if l.strip()]
        equal, report = compare(got, rows, a.scoring_pass)
    except (InputError, FileNotFoundError) as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=1))
    return 0 if equal else 1


if __name__ == "__main__":
    sys.exit(main())
