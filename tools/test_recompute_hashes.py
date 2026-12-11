"""Tests for tools/recompute_hashes.py on invented fixtures (tools/fixtures/). Stdlib only.
Run from the kit's root folder: python3 tools/test_recompute_hashes.py"""
import contextlib
import hashlib
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recompute_hashes as rh  # noqa: E402

FIX = HERE / "fixtures"
EPS = str(FIX / "episodes.json")


def run(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = rh.main(args)
    return code, out.getvalue(), err.getvalue()


def h(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# 1. Which hash function applies the strip.
raw = "  \n Dermatologist (monthly)\t \n"
assert rh.answer_sha256_from_raw(raw) == h(raw.strip()) == rh.answer_sha256(raw.strip())
assert rh.answer_sha256(raw) != h(raw.strip())

# 2. The documented label md_flat stays md_flat; the harness label mdflat becomes md_flat; unknown labels are errors.
assert rh.arm_label({"arm": "md_flat"}) == "md_flat"
assert rh.arm_label({"arm": "mdflat"}) == "md_flat"
assert rh.arm_label({"arm": "system_a"}) == "system_a"
assert rh.arm_label({"arm": "private_name"}, "private_name") == "system_a"
for bad in ({"arm": "md-flat"}, {"arm": None}, {}):
    try:
        rh.arm_label(bad)
        raise AssertionError(f"accepted {bad}")
    except rh.InputError:
        pass

code, out, _ = run(["--episodes", EPS, str(FIX / "run")])
rows = [json.loads(l) for l in out.splitlines()]
assert code == 0 and {r["arm"] for r in rows} == {"md_flat"} and len(rows) == 2, (code, rows)

with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    ds = td / "rows.jsonl"
    ds.write_text("".join(json.dumps({"arm": r["arm"], "question_id": r["question_id"], "scoring_pass": "p1",
                                      "answer_sha256": r["answer_sha256"]}) + "\n" for r in rows))
    # 3. Complete equality exits 0.
    code, out, _ = run(["--episodes", EPS, "--compare", str(ds), "--pass", "p1", str(FIX / "run")])
    assert code == 0 and json.loads(out)["complete_equality"] is True
    # 4. An unknown --pass is an input error, not a 0/0 success.
    code, out, err = run(["--episodes", EPS, "--compare", str(ds), "--pass", "typo", str(FIX / "run")])
    assert code == 2 and "no rows" in err and out == ""
    # 5. A folder that does not exist, or holds no records, is an input error.
    code, _, err = run(["--episodes", EPS, str(td / "missing")])
    assert code == 2 and "no such folder" in err
    (td / "empty").mkdir()
    code, _, err = run(["--episodes", EPS, str(td / "empty")])
    assert code == 2 and "no records" in err
    # 6. An extra folder record prevents success.
    one = td / "one.jsonl"
    one.write_text(ds.read_text().splitlines()[0] + "\n")
    code, out, _ = run(["--episodes", EPS, "--compare", str(one), "--pass", "p1", str(FIX / "run")])
    assert code == 1 and json.loads(out)["folder_rows_not_in_dataset"] == 1
    # 7. A duplicated key on either side is an input error (the same folder given twice).
    code, _, err = run(["--episodes", EPS, "--compare", str(ds), "--pass", "p1", str(FIX / "run"), str(FIX / "run")])
    assert code == 2 and "duplicated" in err
    dup = td / "dup.jsonl"
    dup.write_text(ds.read_text() + ds.read_text().splitlines()[0] + "\n")
    code, _, err = run(["--episodes", EPS, "--compare", str(dup), "--pass", "p1", str(FIX / "run")])
    assert code == 2 and "duplicated" in err
    # 8. An unknown arm label in a record is an input error.
    bad = td / "bad"
    shutil.copytree(FIX / "run", bad)
    rec = bad / "arm" / "records" / "ep_x.json"
    rec.write_text(rec.read_text().replace('"md_flat"', '"mdflt"'))
    code, _, err = run(["--episodes", EPS, str(bad)])
    assert code == 2 and "unknown arm label" in err

    # 9. Generation mode refuses records and episode files that would print nothing, or print the wrong thing, with
    #    exit 0 (the sign-off review's cases first). Each mutation edits a fresh copy of the fixture record.
    base = json.loads((FIX / "run" / "arm" / "records" / "ep_x.json").read_text())
    held = dict(base, held=True)
    RECORD_MUTATIONS = {
        "answers emptied": dict(base, answers={}),
        "answer phase keys after/before": dict(base, answers={"before": base["answers"]["before_questions"],
                                                              "after": base["answers"]["after_questions"]}),
        "held record with questions emptied": dict(held, questions={}),
        "held record with an empty phase": dict(held, questions={"before_questions": [], "after_questions":
                                                                 base["questions"]["after_questions"]}),
        "an answer missing": dict(base, answers={"before_questions": [], "after_questions":
                                                 base["answers"]["after_questions"]}),
        "an answer given twice": dict(base, answers={"before_questions": base["answers"]["before_questions"] * 2,
                                                     "after_questions": base["answers"]["after_questions"]}),
        "an answer not a string": dict(base, answers={"before_questions": [{"question": "What colour is the kettle?",
                                                                            "answer": 7}],
                                                      "after_questions": base["answers"]["after_questions"]}),
        "a question not in the episode": dict(base, answers={"before_questions": [{"question": "Who?", "answer": "x"}],
                                                             "after_questions": base["answers"]["after_questions"]}),
        "an episode not in the episode file": dict(base, episode_id="ep_y"),
        "no episode_id": {k: v for k, v in base.items() if k != "episode_id"},
        "not an object": [base],
    }
    for name, record in RECORD_MUTATIONS.items():
        d = td / "m"
        if d.exists():
            shutil.rmtree(d)
        (d / "arm" / "records").mkdir(parents=True)
        (d / "arm" / "records" / "ep_x.json").write_text(json.dumps(record))
        code, out, err = run(["--episodes", EPS, str(d)])
        assert code == 2 and out == "" and err.startswith("input error:"), (name, code, out, err)
    (d / "arm" / "records" / "ep_x.json").write_text("{not json")
    code, out, err = run(["--episodes", EPS, str(d)])
    assert code == 2 and out == "", "non-JSON record"
    # The held fixture, complete, is accepted: two null hashes.
    (d / "arm" / "records" / "ep_x.json").write_text(json.dumps(held))
    code, out, _ = run(["--episodes", EPS, str(d)])
    assert code == 0 and [json.loads(l)["answer_sha256"] for l in out.splitlines()] == [None, None]
    # An episode file holding the same episode twice is refused, not last-one-wins.
    eps2 = td / "eps2.json"
    one_ep = json.loads(Path(EPS).read_text())
    eps2.write_text(json.dumps(one_ep * 2))
    code, out, err = run(["--episodes", str(eps2), str(FIX / "run")])
    assert code == 2 and "more than once" in err
    for bad_eps in ("[]", "{}", "not json"):
        eps2.write_text(bad_eps)
        code, out, err = run(["--episodes", str(eps2), str(FIX / "run")])
        assert code == 2 and out == "", bad_eps

# 10. Unknown arguments and a missing --episodes are refused by the parser (exit 2).
for args in (["--episodes", EPS, "--bogus", str(FIX / "run")], [str(FIX / "run")]):
    with contextlib.redirect_stderr(io.StringIO()):
        try:
            rh.main(args)
            raise AssertionError(f"accepted {args}")
        except SystemExit as e:
            assert e.code == 2

print(f"ok: hash paths, arm labels, complete equality, unknown pass, missing and empty folders, extra rows, "
      f"duplicate keys, unknown arm, {len(RECORD_MUTATIONS) + 1} malformed records, duplicated and malformed "
      f"episode files, unknown arguments")
