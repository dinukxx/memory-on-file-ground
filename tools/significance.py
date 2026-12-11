"""The two pre-committed significance tests, computed from the dataset rows alone. Stdlib only, except numpy, which the
pre-committed primary test needs. Written for this kit (NOT AS-RUN). From the kit's root folder:

    python3 tools/significance.py ../memory-on-file-ground-results/data/rows.jsonl     # prints the result as JSON

It prints and writes no file. The recorded output ships as results/significance-p1.json (the same command with
"> results/significance-p1.json" added).

What it computes (preregistrations/SIGNIFICANCE-PRECOMMITMENT-20261209.REDACTED.md; no other test is run):
  * Data: scoring_pass "p1" (the counted reference), after-change questions, 355 per arm, credited by the same rule as
    tools/score_dataset.py (a held question counts wrong). Questions are paired across arms by question_id.
  * Primary test, AS PRE-COMMITTED: episode-level paired sign-flip test. d_e = (system_a credited) - (md_flat credited)
    per episode (episodes in sorted id order); statistic T = sum of d_e; two-sided. Monte Carlo with B = 1,000,000
    random sign vectors from numpy default_rng(seed=20261209), drawn in 10 chunks of 100,000, and
    p = (1 + #{|T*| >= |T_obs|}) / (1 + B). This is the method the pre-commitment specifies; it needs numpy, and runs
    only when numpy is importable (otherwise it is reported as not run, and the pre-committed value is not invented).
    The pre-commitment's prose does not fix the random stream by itself; this code's procedure is the reproducible
    specification: episodes in sorted id order, every episode included (zero-difference episodes too), each chunk an
    array of shape (100,000, episodes) from rng.choice([-1, 1]), 10 chunks, numpy default_rng(seed=20261209).
  * Confirmation, NOT the pre-committed method: the same null distribution computed EXACTLY, by enumerating every sign
    pattern with integer dynamic programming. Stdlib only, no seed. The Monte Carlo estimates this exact value.
  * Secondary test: exact two-sided McNemar test on the discordant questions, b (system_a right, md_flat wrong) against
    c (the reverse): p = min(1, 2 * P(Binomial(b + c, 1/2) <= min(b, c))).
  * Claim rule: the governing p is the larger of the primary (Monte Carlo) p and the McNemar p, and the output names
    which test that is; significant only if it is below 0.05. Without numpy the primary is not run, and NO claim is
    made: governing_p and significant are null. The exact confirmation never governs.
"""
import collections
import json
import math
import sys
from fractions import Fraction
from pathlib import Path


def credited(rows, scoring_pass):
    """{arm: {question_id: bool}} for after-change questions, by the after-and-before rule."""
    rows = [r for r in rows if r["scoring_pass"] == scoring_pass]
    before = {(r["arm"], r["pair_id"]): r["verdict"] is True for r in rows if r["phase"] == "before"}
    out = collections.defaultdict(dict)
    for r in rows:
        if r["phase"] != "after":
            continue
        ok = r["verdict"] is True
        if r["task"] in ("Cas", "Abs", "Del"):
            ok = ok and before.get((r["arm"], r["pair_id"]), False)
        out[r["arm"]][r["question_id"]] = ok
    return out


def exact_sign_flip_p(diffs, t_obs):
    dist = {0: 1}
    for d in diffs:
        new = collections.Counter()
        for total, count in dist.items():
            new[total + d] += count
            new[total - d] += count
        dist = new
    hits = sum(n for t, n in dist.items() if abs(t) >= abs(t_obs))
    return Fraction(hits, sum(dist.values()))


def monte_carlo_p(diffs, t_obs, seed=20261209, draws=1_000_000, chunk=100_000):
    try:
        import numpy as np
    except ImportError:
        return None
    dv = np.array(diffs, dtype=np.int64)
    rng = np.random.default_rng(seed=seed)
    ge = 0
    for _ in range(draws // chunk):
        s = rng.choice(np.array([-1, 1], dtype=np.int64), size=(chunk, len(dv)))
        ge += int((np.abs(s @ dv) >= abs(t_obs)).sum())
    return {"count_ge": ge, "draws": draws, "seed": seed, "numpy": np.__version__, "p": (1 + ge) / (1 + draws)}


def exact_mcnemar_p(b, c):
    n, k = b + c, min(b, c)
    return min(Fraction(1), Fraction(2 * sum(math.comb(n, i) for i in range(k + 1)), 2 ** n))


def main(argv):
    """The rows are checked exactly as tools/score_dataset.py checks them; any input error exits 2 with a message."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import score_dataset
    if len(argv) != 1 or argv[0].startswith("-"):
        print("usage: python3 tools/significance.py ROWS.jsonl   (exactly one argument)", file=sys.stderr)
        return 2
    try:
        rows = score_dataset.load(argv[0])
        score_dataset.validate(rows)
    except score_dataset.InputError as e:
        print(f"input error: {e}", file=sys.stderr)
        return 2
    cr = credited(rows, "p1")
    a, m = cr["system_a"], cr["md_flat"]
    if set(a) != set(m):
        sys.exit("the arms' after-change questions differ; refusing to pair")
    episode = {q: q.split(":")[0] for q in a}
    d = collections.Counter()
    for q in a:
        d[episode[q]] += int(a[q]) - int(m[q])
    diffs = [d[e] for e in sorted(set(episode.values()))]
    t_obs = sum(diffs)
    b = sum(1 for q in a if a[q] and not m[q])
    c = sum(1 for q in a if m[q] and not a[q])
    p_exact, p_mcn = exact_sign_flip_p(diffs, t_obs), exact_mcnemar_p(b, c)
    mc = monte_carlo_p(diffs, t_obs)
    p_primary = mc["p"] if mc else None
    if mc:
        governing = max(p_primary, float(p_mcn))
        governing_test = ("primary: episode-level permutation test (Monte Carlo)" if p_primary >= float(p_mcn)
                          else "secondary: exact McNemar test")
    else:
        governing, governing_test = None, None
    result = {
        "source": "scoring_pass p1 (the counted reference)",
        "questions_per_arm": len(a),
        "credited": {"system_a": sum(a.values()), "md_flat": sum(m.values())},
        "episodes": len(diffs),
        "episodes_nonzero_d": sum(1 for x in diffs if x),
        "d_distribution": {str(k): v for k, v in sorted(collections.Counter(diffs).items())},
        "T_obs": t_obs,
        "primary_test": {
            "method": "episode-level paired sign-flip test, two-sided, Monte Carlo, 1,000,000 draws, numpy "
                      "default_rng(seed=20261209), p = (1 + count) / (1 + B): the pre-committed method",
            "p": p_primary,
            "detail": mc if mc else "not run here: numpy is not installed. The pre-committed run recorded "
                                    "p = 0.08827891172108827 (88,278 of 1,000,000).",
        },
        "confirmation_of_primary": {
            "method": "the same sign-flip null distribution, enumerated exactly by integer dynamic programming; "
                      "stdlib only, no seed; NOT the pre-committed method, reported beside it",
            "p": float(p_exact),
            "p_as_fraction": f"{p_exact.numerator}/{p_exact.denominator}",
        },
        "secondary_test": {
            "method": "exact two-sided McNemar test on the discordant questions (pre-committed)",
            "b_system_a_right_md_flat_wrong": b, "c_md_flat_right_system_a_wrong": c, "p": float(p_mcn),
        },
        "governing_p": governing,
        "governing_test": governing_test,
        "alpha": 0.05,
        "significant": None if governing is None else governing < 0.05,
        "claim": ("no claim: the pre-committed primary test was not run (numpy is not installed)" if governing is None
                  else "the gap is not established: not statistically significant at 0.05" if governing >= 0.05
                  else "the gap is statistically significant on this benchmark"),
    }
    print(json.dumps(result, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
