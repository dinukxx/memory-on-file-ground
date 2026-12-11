"""Recompute the reported figures from the dataset rows alone. Stdlib only. Written for this kit (NOT AS-RUN).
MIT licence (the kit's LICENSE). The scoring rule follows MEME-public (MIT, Copyright (c) 2026 The MEME Authors);
both notices are in the kit (LICENSE, third_party/MEME-public/LICENSE), and MEME's is also in the dataset card.

    python3 score_dataset.py data/rows.jsonl     (from the dataset folder)
    python3 tools/score_dataset.py ../memory-on-file-ground-results/data/rows.jsonl     (from the kit folder)

Scoring rule (MEME's after-change scoring, as the judge driver's score() applied it; that driver is withheld):
  * Only after-change rows ("phase": "after") are scored; the denominator is every after-change row of the arm,
    held rows included.
  * Task types Cas, Abs and Del: an after-change row is credited only if its verdict is true AND the before-change row
    with the same pair_id (same arm, same scoring_pass) has verdict true. A missing or held before row counts false.
  * A held row ("status": "held", verdict null) is counted wrong.
Figures:
  as run (counted)  = scoring_pass "p1".
  rescore           = scoring_pass "p2-rescore".
  corrected         = "p1" rows with every row of episode sw_044 (both arms) replaced by the "sw044-correction" rows.
  rescore agreement = per arm, how many questions judged in both "p1" and "p2-rescore" got the same verdict.
  g1_regeneration   = its own population, never pooled into the 355 denominator or the reference figures: blocks 3 and 6
                      regenerated ("g1-regen" rows) against the same episodes' "p1" rows, per arm, over the episodes
                      that completed (a record, not held) in both runs on that arm, with the
                      preregistered tests: (a) each arm's accuracy within 0.10 absolute; (b) same sign of the
                      system_a minus md_flat difference, tested only if the counted difference is not within 0.05
                      of zero; (c) item-level verdict agreement per arm, reported without a threshold. Result:
                      "holds" = (a) on both arms and, only when tested, (b) (see g1_regeneration).
Input checks: before any figure is computed, every row is checked (see validate): fields, types, vocabularies, ids,
unique keys, complete pairs, and the four passes on both arms with matching question sets. Any failure exits 2 with
a message naming the row or pass, and prints no figures. Exactly one argument is accepted.
"""
import collections
from fractions import Fraction
import json
import re
import sys


def credited(rows):
    before = {(r["arm"], r["pair_id"]): r["verdict"] is True for r in rows if r["phase"] == "before"}
    out = collections.Counter()
    den = collections.Counter()
    for r in rows:
        if r["phase"] != "after":
            continue
        den[r["arm"]] += 1
        ok = r["verdict"] is True
        if r["task"] in ("Cas", "Abs", "Del"):
            ok = ok and before.get((r["arm"], r["pair_id"]), False)
        out[r["arm"]] += int(ok)
    return {arm: f"{out[arm]}/{den[arm]}" for arm in sorted(den)}


G1_EPISODES = ([f"pl_{i:03d}" for i in range(11, 16)] + [f"sw_{i:03d}" for i in range(11, 16)]
               + [f"pl_{i:03d}" for i in range(26, 31)] + [f"sw_{i:03d}" for i in range(27, 31)])


def completed(rows, arm):
    """Episodes with a record on this arm that is not held (G1 addendum 1: "a record exists and is not held")."""
    eps = {r["episode_id"] for r in rows if r["arm"] == arm}
    held = {r["episode_id"] for r in rows if r["arm"] == arm and r["status"] == "held"}
    return eps - held


def g1_regeneration(p1, regen):
    """Blocks 3 and 6, regenerated versus counted. A separate population; nothing here enters the reference figures.

    Comparison set, per arm (G1 addendum 1, item 2): the blocks' episodes that completed in both the counted run (p1)
    and the regeneration, where completed means a record exists and is not held. Episodes leaving the set are listed.
    Acceptance, as this release reads the preregistration: holds = (a) on both arms and, only when tested, (b). The
    preregistration says (b) is "reported, not tested" when the counted difference is within 0.05 of zero, and then
    "Holds = (a) on both arms and (b)" without saying what an untested (b) means; this code treats an untested (b) as
    not part of the conjunction, and reports (b)'s numbers either way.
    """
    res = {"comparison_set": {}}
    counted, regenerated = [], []
    for arm in ("system_a", "md_flat"):
        c_done, r_done = completed(p1, arm), completed(regen, arm)
        keep = sorted(e for e in G1_EPISODES if e in c_done and e in r_done)
        res["comparison_set"][arm] = {
            "episodes": len(keep),
            "left_the_set": {e: ("not completed in the counted run" if e not in c_done else "")
                             + (" and " if e not in c_done and e not in r_done else "")
                             + ("not completed in the regeneration" if e not in r_done else "")
                             for e in G1_EPISODES if e not in keep}}
        counted += [r for r in p1 if r["arm"] == arm and r["episode_id"] in keep]
        regenerated += [r for r in regen if r["arm"] == arm and r["episode_id"] in keep]
    acc = {}
    for name, rows in (("counted_p1", counted), ("regenerated", regenerated)):
        c = credited(rows)
        res[name] = c
        acc[name] = {a: Fraction(int(v.split("/")[0]), int(v.split("/")[1])) for a, v in c.items()}
    # Exact fractions, so a difference of exactly 0.10 (or a gap of exactly 0.05) is compared exactly, not as a float.
    a_ok = {arm: abs(acc["regenerated"][arm] - acc["counted_p1"][arm]) <= Fraction(1, 10) for arm in acc["counted_p1"]}
    res["a_each_arm_within_0.10"] = {arm: {"difference": round(float(acc["regenerated"][arm] - acc["counted_p1"][arm]), 4),
                                          "holds": ok} for arm, ok in a_ok.items()}
    gap_c = acc["counted_p1"]["system_a"] - acc["counted_p1"]["md_flat"]
    gap_r = acc["regenerated"]["system_a"] - acc["regenerated"]["md_flat"]
    tested = abs(gap_c) > Fraction(1, 20)
    same = (gap_c > 0) == (gap_r > 0) and gap_c != 0 and gap_r != 0
    res["b_same_sign"] = {"counted_gap": round(float(gap_c), 4), "regenerated_gap": round(float(gap_r), 4), "tested": tested,
                          "same_sign": same, "holds": same if tested else None}
    agree = {}
    reg = {(r["arm"], r["question_id"]): r["verdict"] for r in regenerated}
    for arm in ("md_flat", "system_a"):
        pairs = [(r["verdict"], reg[(arm, r["question_id"])]) for r in counted
                 if r["arm"] == arm and (arm, r["question_id"]) in reg]
        agree[arm] = f"{sum(x == y for x, y in pairs)}/{len(pairs)}"
    res["c_item_agreement"] = agree
    res["acceptance_reading"] = "holds = (a) on both arms and, only when tested, (b)"
    res["result"] = "holds" if all(a_ok.values()) and (same if tested else True) else "did not hold"
    return res


def rescore_agreement(p1, p2):
    """Verdict agreement between judge pass 1 and the rescore, per arm, over the questions both passes judged."""
    second = {(r["arm"], r["question_id"]): r["verdict"] for r in p2 if r["status"] != "held"}
    out = {}
    for arm in ("md_flat", "system_a"):
        pairs = [(r["verdict"], second[(arm, r["question_id"])]) for r in p1
                 if r["arm"] == arm and r["status"] != "held" and (arm, r["question_id"]) in second]
        out[arm] = f"{sum(x == y for x, y in pairs)}/{len(pairs)}"
    return out


FIELDS = {"record_id", "arm", "episode_id", "question_id", "task", "phase", "pair_id", "scoring_pass", "verdict",
          "judge_called", "answer_sha256", "status"}
ARMS = ("system_a", "md_flat")
TASKS = ("Cas", "Abs", "Del")
PHASES = ("before", "after")
# scoring_pass -> (record_id generation, statuses allowed)
PASSES = {"p1": ("counted", ("scored", "held")), "p2-rescore": ("counted", ("scored", "held")),
          "sw044-correction": ("sw044-rerun", ("corrected-rerun",)), "g1-regen": ("g1-regen", ("regenerated",))}
EPISODE = re.compile(r"[a-z]+_[0-9]{3}")
SHA = re.compile(r"[0-9a-f]{64}")


class InputError(Exception):
    pass


def validate(rows):
    """Refuse anything that is not a well-formed copy of this dataset, so no figure is ever computed from it.
    Checks: field set and types; vocabularies (arm, task, phase, scoring_pass, status, record_id generation); ids that
    agree with each other; held <=> verdict null <=> answer_sha256 null <=> judge_called false; unique
    (arm, scoring_pass, question_id) and (arm, scoring_pass, pair_id, phase); every pair has exactly one before and one
    after row with one task; and the populations the figures need (see main)."""
    seen_q, seen_p = set(), set()
    pairs = collections.defaultdict(list)
    for n, r in enumerate(rows, 1):
        where = f"row {n}"
        if not isinstance(r, dict) or set(r) != FIELDS:
            got = sorted(r) if isinstance(r, dict) else type(r).__name__
            raise InputError(f"{where}: fields {got}, expected {sorted(FIELDS)}")
        for k in ("record_id", "arm", "episode_id", "question_id", "task", "phase", "pair_id", "scoring_pass", "status"):
            if not isinstance(r[k], str):
                raise InputError(f"{where}: {k} must be a string, got {r[k]!r}")
        for k, allowed in (("arm", ARMS), ("task", TASKS), ("phase", PHASES), ("scoring_pass", tuple(PASSES))):
            if r[k] not in allowed:
                raise InputError(f"{where}: {k} {r[k]!r} is not one of {', '.join(allowed)}")
        gen, statuses = PASSES[r["scoring_pass"]]
        if r["status"] not in statuses:
            raise InputError(f"{where}: status {r['status']!r} is not allowed in pass {r['scoring_pass']!r} "
                             f"(allowed: {', '.join(statuses)})")
        ep = r["episode_id"]
        if not EPISODE.fullmatch(ep):
            raise InputError(f"{where}: episode_id {ep!r} is not of the form pl_006 / sw_044")
        if r["record_id"] != f"{gen}:{r['arm']}:{ep}":
            raise InputError(f"{where}: record_id {r['record_id']!r} should be {gen}:{r['arm']}:{ep}")
        qp = r["question_id"].split(":")
        if len(qp) != 3 or qp[0] != ep or qp[1] != r["phase"] or not qp[2].isdigit():
            raise InputError(f"{where}: question_id {r['question_id']!r} should be {ep}:{r['phase']}:<index>")
        pp = r["pair_id"].split(":")
        if len(pp) != 2 or pp[0] != ep or not (pp[1][:1] == "p" and pp[1][1:].isdigit()):
            raise InputError(f"{where}: pair_id {r['pair_id']!r} should be {ep}:p<n>")
        held = r["status"] == "held"
        if held:
            if not (r["verdict"] is None and r["answer_sha256"] is None and r["judge_called"] is False):
                raise InputError(f"{where}: a held row needs verdict null, answer_sha256 null, judge_called false")
        else:
            if not isinstance(r["verdict"], bool):
                raise InputError(f"{where}: verdict must be true or false, got {r['verdict']!r}")
            if r["judge_called"] is not True:
                raise InputError(f"{where}: judge_called must be true on a judged row, got {r['judge_called']!r}")
            if not (isinstance(r["answer_sha256"], str) and SHA.fullmatch(r["answer_sha256"])):
                raise InputError(f"{where}: answer_sha256 must be 64 lower-case hex characters")
        kq = (r["arm"], r["scoring_pass"], r["question_id"])
        kp = (r["arm"], r["scoring_pass"], r["pair_id"], r["phase"])
        if kq in seen_q:
            raise InputError(f"{where}: duplicated (arm, scoring_pass, question_id) {kq}")
        if kp in seen_p:
            raise InputError(f"{where}: duplicated (arm, scoring_pass, pair_id, phase) {kp}")
        seen_q.add(kq)
        seen_p.add(kp)
        pairs[(r["arm"], r["scoring_pass"], r["pair_id"])].append(r)
    for k, rs in pairs.items():
        if sorted(x["phase"] for x in rs) != ["after", "before"] or len({x["task"] for x in rs}) != 1:
            raise InputError(f"pair {k}: needs one before and one after row with the same task")
    by = collections.defaultdict(list)
    for r in rows:
        by[r["scoring_pass"]].append(r)
    qs = lambda rs, arm: {r["question_id"] for r in rs if r["arm"] == arm}  # noqa: E731
    for sp in PASSES:
        for arm in ARMS:
            if not qs(by[sp], arm):
                raise InputError(f"pass {sp!r} has no rows for arm {arm!r}")
        if qs(by[sp], "system_a") != qs(by[sp], "md_flat"):
            raise InputError(f"pass {sp!r}: the two arms do not have the same questions")
    if qs(by["p1"], "md_flat") != qs(by["p2-rescore"], "md_flat"):
        raise InputError("passes 'p1' and 'p2-rescore' do not have the same questions")
    if {r["episode_id"] for r in by["sw044-correction"]} != {"sw_044"} or \
            qs(by["sw044-correction"], "md_flat") != {q for q in qs(by["p1"], "md_flat") if q.startswith("sw_044:")}:
        raise InputError("pass 'sw044-correction' must hold exactly the p1 questions of episode sw_044")
    regen_q = qs(by["g1-regen"], "md_flat")
    if not {r["episode_id"] for r in by["g1-regen"]} <= set(G1_EPISODES) or not regen_q <= qs(by["p1"], "md_flat"):
        raise InputError("pass 'g1-regen' must hold only p1 questions of the G1 episodes (blocks 3 and 6)")
    return by


USAGE = "usage: python3 score_dataset.py ROWS.jsonl   (exactly one argument: the dataset's data/rows.jsonl)"


def load(path):
    rows = []
    try:
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                if line.strip():
                    try:
                        rows.append(json.loads(line))
                    except json.JSONDecodeError as e:
                        raise InputError(f"line {n}: not JSON ({e.msg})")
    except OSError as e:
        raise InputError(f"{path}: {e.strerror}")
    if not rows:
        raise InputError(f"{path}: no rows")
    return rows


def main(argv) -> int:
    """Exit 0 with the figures on stdout; exit 2 with a message on stderr for any input error (nothing on stdout)."""
    if len(argv) != 1 or argv[0].startswith("-"):
        print(USAGE, file=sys.stderr)
        return 2
    try:
        by = validate(load(argv[0]))
    except InputError as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    corrected = [r for r in by["p1"] if r["episode_id"] != "sw_044"] + by["sw044-correction"]
    sw = lambda rs: [r for r in rs if r["episode_id"] == "sw_044"]  # noqa: E731
    res = {"as_run_p1": credited(by["p1"]), "rescore_p2": credited(by["p2-rescore"]),
           "corrected_sw044": credited(corrected),
           "sw_044_as_run": credited(sw(by["p1"])), "sw_044_rerun": credited(by["sw044-correction"]),
           "held_rows_p1": sum(r["status"] == "held" for r in by["p1"]),
           "held_after_rows_p1": sum(r["status"] == "held" and r["phase"] == "after" for r in by["p1"]),
           "rescore_verdict_agreement_p1_p2": rescore_agreement(by["p1"], by["p2-rescore"]),
           "g1_regeneration": g1_regeneration(by["p1"], by["g1-regen"])}
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
