# memory-on-file-ground: scoring kit

This kit fetches the **MEME** episodes and checks them against a pinned sha256. It re-aggregates the released
per-question verdicts into the figures listed below, computes the two pre-committed significance tests, and hashes a
rerun's answers so they can be compared with ours. **It does not run either arm**, because the run-side code is withheld
for both (see `WITHHELD.md`).

MEME is the benchmark of Seokwon Jung, Alexander Rubinstein, Arnas Uselis, Sangdoo Yun and Seong Joon Oh
(arXiv:2605.12477, v3). Credit for the benchmark, its episodes, its judge prompts and its MD-flat baseline belongs to
them. Their code is MIT-licensed (`third_party/MEME-public/LICENSE`); their dataset is CC BY 4.0. Please cite their
paper, arXiv:2605.12477 v3. What in this kit is theirs, and under which notice, is listed in `THIRD_PARTY.md`.

<!-- release:begin -->
- **Release version:** `1.0.0` (public release accompanying the replication note)
- **Scoring kit:** https://github.com/dinukxx/memory-on-file-ground
- **Dataset (per-question ids, verdicts, answer hashes):** https://huggingface.co/datasets/dinukxx/memory-on-file-ground-results
- **Replication note:** https://gehanpanapitiya.com/memory-on-file-ground
- **Release archive sha256:** published with the replication note and in the GitHub release description, not in this file: this file is inside the archive, so its own hash cannot be written here
- **MEME paper:** Seokwon Jung, Alexander Rubinstein, Arnas Uselis, Sangdoo Yun, Seong Joon Oh. arXiv:2605.12477 v3 (submitted 27 Nov 2026), https://arxiv.org/abs/2605.12477v3
- **MEME dataset:** https://huggingface.co/datasets/meme-benchmark/MEME at revision `7d02962893e7274cd76405b537516ecb824dfc9f`; episode file `meme_filler32k.json`, sha256 `b3c910f4a00848fa4a4dba5b088208114627dc5a94c457c2888fd98b6b5087a8` (CC BY 4.0)
- **MEME code:** https://github.com/SeokwonJung-Jay/MEME-public at commit `c34f44be3a99078e9fb2afeb355abd6325083333` (MIT (Copyright (c) 2026 The MEME Authors))
<!-- release:end -->

**Corrections:** nothing in this kit or the dataset is edited silently after publication; any correction is a new
version (1.0.1 onward) with a dated entry in `CHANGELOG.md` saying what changed and why.

**Our account, not evidence.** Every statement in this kit about how the run was conducted (which code ran, what was
checked and when, which model served a call, what a review or a Codex check found, what an unpublished original says)
is the authors' account unless the kit ships the evidence for it. A reader of this kit cannot verify those statements,
because the records they rest on are withheld. Statements about MEME's public code and data can be checked against
the public sources at the pinned revisions above.

## The two arms

One replication run of MEME was made on two arms, labelled `system_a` and `md_flat` throughout the dataset and this kit:

- `md_flat`: MEME's own MD-flat baseline.
- `system_a`: our own alternative memory system.

Neither arm can be rerun from this kit. What the kit establishes is arithmetic: the released verdicts reproduce the
reported figures and the significance results. It cannot show that those verdicts came from the run described here.
The answers, run records, judge inputs and run-side code are not published. This is **a reproducible aggregation of
supplied verdicts**, not an independently reproducible or fully auditable experiment.

On the file's own ground, and without using the capabilities that distinguish it, `system_a` held its own: 85.4%
against 80.6% for `md_flat` as counted (303/355 against 286/355), with 43 questions only `system_a` answered correctly
against 26 the other way, a lead that is not statistically established. The pre-registered threshold, two-sided
p < 0.05, was not met: the primary episode-level permutation test gives p = 0.0883 and the secondary McNemar test
p = 0.0533 (`tools/significance.py`, `results/significance-p1.json`). The exclusions favour `system_a`: counted against
it, the gap ranges from +4.6 points down to 0.0 and cannot reverse (`EXCLUSION_RULE.md`, "Which way the exclusions
point"). We tested for a difference and not for equivalence, so we cannot claim the two performed the same. The replication note's reading-cost result
is not reproduced by this kit; see the note.

Both arms used the same two pinned models: `claude-opus-5-5` to read (ingest) and `claude-sonnet-5-5` to answer, with
MEME's own answer prompt. Tasks run: Cascade, Absence, Deletion. Episodes: MEME's `meme_filler32k.json`.

**Judge:** `gpt-5.6-terra`, reasoning effort low, through the Codex CLI, with MEME's judge prompts unchanged
(`JUDGE_PROMPTS.md`). That is the model requested; there is no served-model field to confirm it. MEME's own judge is a
GPT-4o pipeline, so these are not their judge's scores.

## What is in the kit

| path | what it is |
|---|---|
| `CHANGELOG.md` | every version, dated, with what changed and why |
| `fetch/fetch_episodes.py`, `fetch/test_fetch_tamper.py` | download MEME's episode file from the authors' dataset at a pinned revision and refuse it on any sha256 mismatch; a tamper test |
| `tools/score_dataset.py`, `tools/test_score_dataset.py` | recompute the figures listed under "What you can do" from the dataset rows alone; tests of the G1 comparison set and thresholds on invented rows |
| `tools/significance.py`, `results/significance-p1.json` | the two pre-committed significance tests from the dataset rows (the primary as its pre-committed Monte Carlo, plus an exact confirmation), and a recorded output |
| `tools/recompute_hashes.py`, `tools/test_recompute_hashes.py`, `tools/fixtures/` | hash answers by the recipe below; compare run folders in our record format with the dataset; tests on invented fixtures |
| `tools/set_digest.py`, `tools/test_set_digest.py` | the set-digest recipe of `WITHHELD.md` as a function, with a worked example and its test |
| `tools/render_release.py`, `tools/test_render_release.py`, `release.json` | the one source of the version string and cross-links for this README and the dataset card; its tests |
| `meme/judge_prompts/` | MEME's seven judge prompts, byte for byte, with `MANIFEST.json` (sha256 and MEME-public source of each) |
| `meme/mdflat_prompts/` | MEME's MD-flat prompts, byte for byte, with `MANIFEST.json` |
| `preregistrations/` | the six preregistrations and pre-commitments, as redacted copies (each header says what was changed) |
| `EXCLUSION_RULE.md`, `ASRUN.md` | the exclusion rule in words, its shas, which arm the exclusions favour, and a ledger of every episode not counted; which commit ran which batch |
| `WITHHELD.md` | what is not shipped: named files with individual sha256, some files whose sha256 was not recorded, and three sets committed only by an aggregate digest |
| `JUDGE_PROMPTS.md` | the judge prompts' sha256, and our account (from unpublished pass manifests and call logs) that all four scoring passes used them unchanged |
| `THIRD_PARTY.md`, `third_party/MEME-public/LICENSE`, `LICENSE` | what is MEME's and under which notice; MIT for our part |

## What you can do with it

Every command below runs from this kit's root folder with Python 3 (written for the standard library, checked with
Python 3.14; numpy only for the significance test's primary), with the dataset in the sibling folder
`../memory-on-file-ground-results`, as the release archive lays them out. Each tool prints to standard output.

- **Fetch the episodes and check their hash:** `python3 fetch/fetch_episodes.py <dir>` downloads `meme_filler32k.json`
  at the pinned revision and refuses it on any sha256 mismatch. `python3 fetch/test_fetch_tamper.py` shows that a
  one-byte change is refused.
- **Recompute the figures:** `python3 tools/score_dataset.py ../memory-on-file-ground-results/data/rows.jsonl` produces
  exactly these, per arm: the as-run figure (`p1`), the rescore (`p2-rescore`), the corrected figure, sw_044 alone as
  run and as rerun, the count of held rows, the rescore's verdict agreement with pass 1, and, as its own population
  never pooled into the reference figures, the G1 regeneration of blocks 3 and 6 against the same episodes as counted,
  over the episodes that completed in both runs on each arm, with the three pre-registered tests. Before computing
  anything it checks every row (fields, types, permitted values, unique keys, complete pairs, all four passes on both
  arms) and exits 2 with a message naming the problem; `tools/significance.py` applies the same checks. It does not compute
  the reliance counts (see "Not part of 1.0.0" below).
- **Significance:** `python3 tools/significance.py ../memory-on-file-ground-results/data/rows.jsonl` prints the two
  pre-committed tests on `p1` as JSON; a recorded output ships as `results/significance-p1.json`. The primary test is
  run as pre-committed: an episode-level sign-flip test by Monte Carlo, 1,000,000 draws, numpy seed 20261209, giving
  **p = 0.0883** (88,278 of 1,000,000). The pre-commitment's prose does not fix the random stream on its own; the
  script's sampling procedure, described in its docstring, is the reproducible specification. numpy is needed only for
  this test; without it the script makes no claim. Beside it, as a confirmation that needs no seed and is not the
  pre-committed method, the same null distribution is enumerated exactly, giving p = 0.0886. The secondary exact
  McNemar test gives **p = 0.0533** (b = 43, c = 26). The governing p is the larger of the primary and the McNemar p,
  and the output names which test it is (here the primary). The pre-registered threshold of 0.05 is not met: **the gap
  is not established**.
- **Hash a rerun's answers:** `tools/recompute_hashes.py` implements the recipe below and compares with the dataset.
  For a raw answering-call output (the CLI envelope's `result` string, not the envelope JSON), use
  `answer_sha256_from_raw(text)`, which applies the strip. `answer_sha256(text)` hashes a string that is **already**
  stripped, as our records store it. Its input format, a minimal fixture and the meaning of each exit code are in its
  docstring: exit 0 from a comparison means complete equality, 1 a partial or differing match, and 2 an input error (a
  missing or empty folder, a pass with no rows, an unknown arm label, a duplicated key, a duplicated episode, a record
  that does not account for every question of its episode exactly once). Exit 0 without a comparison means at least one
  row was printed.
- **Check the release blocks:** the command below checks both files against `release.json`, keeps the commit the card
  names, and, in a git checkout of the kit, fails if that commit is not the kit's HEAD. Without `--check` it rewrites
  both blocks the same way. It assumes exactly one release block per file.

  ```
  python3 tools/render_release.py --check README.md ../memory-on-file-ground-results/README.md
  ```
- **Run the tests:** `python3 tools/test_recompute_hashes.py`, `python3 tools/test_set_digest.py`,
  `python3 tools/test_score_dataset.py`, `python3 tools/test_render_release.py`, `python3 fetch/test_fetch_tamper.py`.
  All use invented inputs or temporary copies; none needs the network.

What it cannot do: run `system_a`, run `md_flat`, or run the judge end to end. The run-side code is withheld for both
arms, and a judge pass needs answer records and a Codex CLI login.

## Answer hash recipe

`answer_sha256` is the sha256 of the UTF-8 bytes of the answer text after Python's `str.strip()`, in lower-case hex.

- `str.strip()` with no argument, applied once.
- No Unicode normalisation. No newline changes. No case change.
- The answer text itself (the CLI envelope's `result` string), not the envelope JSON; the answer is not parsed.
- A held question has no answer; its hash is `null`, never the hash of an empty string.

Reruns are stochastic, so a rerun whose hash does not match ours is expected and refutes nothing; a match shows that
the same answer text was produced.

## What each pre-registration preceded

These are dated analysis commitments. Each was written before the data its own analysis uses had been computed, but
several were written after earlier results had been seen. Their dates rest on file times only (no external
timestamp); the originals are not published, and each copy carries its original's sha256. By our account, the copies
are faithful to the originals apart from what each copy's header declares: internal pointers removed without a marker,
marked redactions, the uniform `System A` substitution and appended `[NOTE: ...]` lines. A reader of this kit cannot
verify that, because the originals are withheld.

| document | written before | already seen when it was written |
|---|---|---|
| G1 reproduction preregistration | any judge call on the full run (about 3 hours before) | all answers existed, unscored; the 6 Dec slice-1 judging of old block 1 and earlier method runs (its own text says so) |
| G1 addendum 1 | any block-regeneration call (2 min 15 s before) | **judge pass 1, the counted result** (its own text says so) |
| sw_044 correction preregistration | any rerun call (hours before) | pass 1, including sw_044 held on System A |
| sw_044 addenda 1 and 2 | any rerun call | pass 1; addendum 2 also follows the review of the parse fix |
| significance pre-commitment | either test being computed (28 s before) | both arms' totals (303 and 286) and the per-task and per-family breakdowns; no discordant count, episode difference or p-value (its own text says so) |

## Not part of 1.0.0

The pre-registrations commit to analyses whose results do not ship in this release:

- **The reliance counts** in sw_044 addendum 1 (462 of 501 and 184 of 184) and the sw_044 rerun's reliance results. No
  supporting records or rerun reliance results are included, so those figures are not checkable here.
- **The share of answers quoting episode text** (709 of 1,410, below). It is not checkable without the answer text,
  which is withheld for the reason given.

These are out of scope for 1.0.0, not refuted or withdrawn.

## Why there is no answer text

About half of our answers (709 of 1,410, by exact match against the session text) quote MEME's episode text verbatim,
and we will not redistribute the benchmark's episodes. So this kit and the dataset carry identifiers, verdicts and
answer hashes only, and the episodes come from the authors' own dataset through `fetch/`.

## Licence

Our part of this kit: MIT (`LICENSE`). MEME-public material: MIT, "Copyright (c) 2026 The MEME Authors"
(`third_party/MEME-public/LICENSE`). MEME's dataset, which this kit does not contain: CC BY 4.0.
