"""Tests for tools/score_dataset.py's G1 comparison set and acceptance reading, on invented rows. Stdlib only.
Run from the kit's root folder: python3 tools/test_score_dataset.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_dataset as sd  # noqa: E402


def rows(arm, ep, verdict=True, status="scored", sp="p1"):
    out = []
    for ph in ("before", "after"):
        out.append({"arm": arm, "episode_id": ep, "question_id": f"{ep}:{ph}:0", "pair_id": f"{ep}:p0",
                    "task": "Cas", "phase": ph, "scoring_pass": sp, "status": status,
                    "verdict": None if status == "held" else verdict})
    return out


EPS = ["pl_011", "pl_012", "sw_027"]
p1, regen = [], []
for arm in ("system_a", "md_flat"):
    for ep in EPS:
        p1 += rows(arm, ep)
        regen += rows(arm, ep, sp="g1-regen", status="regenerated")

# 1. Everything completed on both arms: 3 episodes per arm, nothing left the set, holds.
r = sd.g1_regeneration(p1, regen)
assert r["comparison_set"]["system_a"]["episodes"] == 3 and r["comparison_set"]["md_flat"]["episodes"] == 3
assert r["result"] == "holds" and r["b_same_sign"]["tested"] is False

# 2. A held regenerated episode on system_a leaves system_a's set only, and is reported.
regen2 = [x for x in regen if not (x["arm"] == "system_a" and x["episode_id"] == "pl_012")] \
    + rows("system_a", "pl_012", status="held", sp="g1-regen")
r = sd.g1_regeneration(p1, regen2)
assert r["comparison_set"]["system_a"]["episodes"] == 2 and r["comparison_set"]["md_flat"]["episodes"] == 3
assert r["comparison_set"]["system_a"]["left_the_set"]["pl_012"] == "not completed in the regeneration"
assert r["counted_p1"]["system_a"] == "2/2" and r["counted_p1"]["md_flat"] == "3/3"

# 3. An episode held in the counted run leaves the set; one missing from the regeneration on md_flat leaves md_flat's.
p1b = [x for x in p1 if not (x["arm"] == "system_a" and x["episode_id"] == "sw_027")] \
    + rows("system_a", "sw_027", status="held")
regen3 = [x for x in regen if not (x["arm"] == "md_flat" and x["episode_id"] == "pl_011")]
r = sd.g1_regeneration(p1b, regen3)
assert r["comparison_set"]["system_a"]["left_the_set"]["sw_027"] == "not completed in the counted run"
assert "pl_011" in r["comparison_set"]["md_flat"]["left_the_set"]
assert r["comparison_set"]["md_flat"]["episodes"] == 2

G19 = sd.G1_EPISODES


def arm_rows(arm, eps, n_right, sp, status):
    return [x for i, ep in enumerate(eps) for x in rows(arm, ep, verdict=i < n_right, sp=sp, status=status)]


# 4. 19 episodes. Counted system_a 11/19, md_flat 9/19 (gap 2/19 > 0.05, so (b) is tested). Regenerated system_a
#    10/19, md_flat 11/19: the gap changes sign, so (b) fails; md_flat moves 2/19 > 0.10, so (a) fails there too.
r = sd.g1_regeneration(arm_rows("system_a", G19, 11, "p1", "scored") + arm_rows("md_flat", G19, 9, "p1", "scored"),
                       arm_rows("system_a", G19, 10, "g1-regen", "regenerated")
                       + arm_rows("md_flat", G19, 11, "g1-regen", "regenerated"))
assert r["b_same_sign"]["tested"] is True and r["b_same_sign"]["same_sign"] is False
assert r["a_each_arm_within_0.10"]["md_flat"]["holds"] is False and r["result"] == "did not hold"

# 5. Exact boundaries through g1_regeneration, on 10 of the episodes (the other 9 leave the set, absent from both).
#    Counted system_a 3/10, md_flat 2/10: gap exactly 0.10 > 0.05, tested. Regenerated system_a 4/10 (change exactly
#    +0.10, which must count as within 0.10), md_flat 3/10 (+0.10): (a) holds on both arms, the gap keeps its sign.
#    In floats, 0.4 - 0.3 > 0.10, so the float comparison this replaces would have failed (a) on system_a here.
G10 = G19[:10]
r = sd.g1_regeneration(arm_rows("system_a", G10, 3, "p1", "scored") + arm_rows("md_flat", G10, 2, "p1", "scored"),
                       arm_rows("system_a", G10, 4, "g1-regen", "regenerated")
                       + arm_rows("md_flat", G10, 3, "g1-regen", "regenerated"))
assert 0.4 - 0.3 > 0.10
assert r["comparison_set"]["system_a"]["episodes"] == 10 and len(r["comparison_set"]["system_a"]["left_the_set"]) == 9
assert r["a_each_arm_within_0.10"]["system_a"]["holds"] is True, r
assert r["a_each_arm_within_0.10"]["md_flat"]["holds"] is True, r
assert r["b_same_sign"]["tested"] is True and r["result"] == "holds", r

# 6. The command line refuses every malformed input the sign-off review tried (exit 2, message, no figures), using
#    a small valid dataset built from invented rows. Each mutation is applied to a fresh copy.
import contextlib, copy, io, json, tempfile  # noqa: E401,E402


def cli(args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = sd.main(args)
    return code, out.getvalue(), err.getvalue()


def full_row(arm, ep, phase, k, sp, status, gen, verdict=True):
    held = status == "held"
    return {"record_id": f"{gen}:{arm}:{ep}", "arm": arm, "episode_id": ep, "question_id": f"{ep}:{phase}:{k}",
            "task": "Cas", "phase": phase, "pair_id": f"{ep}:p{k}", "scoring_pass": sp,
            "verdict": None if held else verdict, "judge_called": not held,
            "answer_sha256": None if held else "0" * 64, "status": status}


def valid():
    out = []
    for arm in ("system_a", "md_flat"):
        for sp in ("p1", "p2-rescore"):
            for ep in ("pl_011", "sw_044"):
                out += [full_row(arm, ep, ph, 0, sp, "scored", "counted") for ph in ("before", "after")]
        out += [full_row(arm, "sw_044", ph, 0, "sw044-correction", "corrected-rerun", "sw044-rerun")
                for ph in ("before", "after")]
        out += [full_row(arm, "pl_011", ph, 0, "g1-regen", "regenerated", "g1-regen") for ph in ("before", "after")]
    return out


def set_all(key, value, where=lambda r: True):
    def f(rows):
        for r in rows:
            if where(r):
                r[key] = value
        return rows
    return f


MUTATIONS = {
    "empty file": lambda rows: [],
    "every scoring_pass unknown": set_all("scoring_pass", "unknown"),
    "p1 phases after_questions": set_all("phase", "after_questions", lambda r: r["scoring_pass"] == "p1"),
    "duplicated p1 after row": lambda rows: rows + [next(r for r in rows if r["scoring_pass"] == "p1"
                                                         and r["phase"] == "after")],
    "duplicated p1 before row": lambda rows: rows + [next(r for r in rows if r["scoring_pass"] == "p1"
                                                          and r["phase"] == "before")],
    "every task Cascade": set_all("task", "Cascade"),
    "verdicts as strings": lambda rows: [dict(r, verdict=str(r["verdict"]).lower()) for r in rows],
    "p1 arms renamed other": set_all("arm", "other", lambda r: r["scoring_pass"] == "p1"),
    "a field missing": lambda rows: [{k: v for k, v in r.items() if k != "task"} for r in rows],
    "an extra field": lambda rows: [dict(r, extra=1) for r in rows],
    "judge_called as string": set_all("judge_called", "true"),
    "a held row with a verdict": lambda rows: [dict(rows[0], status="held")] + rows[1:],
    "an after row with no before": lambda rows: [r for r in rows if not (r["scoring_pass"] == "p1"
                                                 and r["phase"] == "before" and r["arm"] == "md_flat")],
    "one arm missing from a pass": lambda rows: [r for r in rows if not (r["scoring_pass"] == "p2-rescore"
                                                                         and r["arm"] == "system_a")],
    "g1-regen outside blocks 3 and 6": set_all("episode_id", "sw_044", lambda r: r["scoring_pass"] == "g1-regen"),
}

with tempfile.TemporaryDirectory() as td:
    good = Path(td) / "rows.jsonl"
    good.write_text("".join(json.dumps(r) + "\n" for r in valid()))
    code, out, err = cli([str(good)])
    assert code == 0 and json.loads(out)["as_run_p1"] == {"md_flat": "2/2", "system_a": "2/2"}, (code, err)
    for name, mutate in MUTATIONS.items():
        bad = Path(td) / "bad.jsonl"
        bad.write_text("".join(json.dumps(r) + "\n" for r in mutate(copy.deepcopy(valid()))))
        code, out, err = cli([str(bad)])
        assert code == 2 and out == "" and err.startswith("input error:"), (name, code, out, err)
    # significance.py applies the same checks: a duplicated row and an extra argument are refused there too.
    import significance  # noqa: E402
    dup = Path(td) / "dup.jsonl"
    dup.write_text("".join(json.dumps(r) + "\n" for r in MUTATIONS["duplicated p1 after row"](valid())))
    for args in ([str(dup)], [str(good), "--bogus"]):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            assert significance.main(args) == 2 and out.getvalue() == "", args
    (Path(td) / "junk.jsonl").write_text("{not json\n")
    for args in ([str(good), "--bogus"], [], ["--bogus"], [str(Path(td) / "missing.jsonl")],
                 [str(Path(td) / "junk.jsonl")]):
        code, out, err = cli(args)
        assert code == 2 and out == "" and err, (args, code)

print("ok: per-arm comparison set (held and missing episodes leave it, and are reported), untested (b), "
      "tested (b) with opposite sign, exact 0.10 and 0.05 boundaries, "
      f"and {len(MUTATIONS)} malformed datasets plus 5 bad command lines refused (significance.py refuses too)")
