<!-- REDACTED COPY (written for this kit). Original: SIGNIFICANCE-PRECOMMITMENT-20261209.md, sha256 f0628ffbc12797c5b984af088a9888c9967897a6bf12f9b58b3c68fb386ce5f0. Written 9 Dec 2026, before either test was computed, per its own heading. Internal pointers (record paths, record ids, internal file paths, work-item labels, an internal project reference) were removed entirely, with no marker: 3 in this copy, each taking only its own clause. Every other removal from the original is a marked [REDACTED: reason]. One substitution, which is not a removal: every occurrence of the arm's own name was replaced with `System A`, uniformly throughout. Nothing else was edited except two appended [NOTE: ...] lines: one after the title (the authors'-account note) and one after a written-in time stamp. Redactions: none. Substitutions: {"System A": 5}. -->

# MEME counted result: significance analysis, pre-commitment (9 Dec 2026, written before either test is computed)

[NOTE: added for this release, not in the original. Every check, count and verification this document reports from withheld code, logs, run records or reviews, including each Codex check, is the authors' account; a reader of this kit cannot verify it, because those records are withheld.]

**Owner decision.** ~23:58 NZDT 9 Dec [NOTE: this time was written from an offset clock; the file's recorded time is 2026-12-09T10:34:50Z], by voice: "yeah run it". Model calls: 0.

**Not yet seen.** When this was written, no discordant pair count, per-episode difference, or p-value had been computed or seen. The per-task and per-family breakdowns had been seen; they are not tested below.

## Data (fixed)

- **Source.** Judge pass 1 (sha256 488bd5fa…), the counted reference.
- **Unit of outcome.** One scored after-change question, credited exactly as `meme.judge.score` does. Cascade, Absence and Deletion are credited only when the same entity's before-answer passed.
- **Pairing.** The 355 questions are paired across arms by (episode, question). System A's 5 held sw_044 questions count as **wrong**, consistent with the counted figure.
- **Arm totals.** 303 (System A) and 286 (MD-flat), so the observed difference is +17 questions (+4.8 points).

## Primary test: episode-level paired permutation (sign-flip) test

- **Unit of analysis:** the episode (93 episodes).
- **Per episode:** d_e = (System A credited) − (MD-flat credited) over that episode's paired questions.
- **Statistic:** T = Σ d_e (the total difference in credited questions; observed T = 17).
- **Null hypothesis:** within each episode the arm labels are exchangeable, so each d_e's sign is equally likely ±.
- **Two-sided**, so the direction is not assumed. p = (1 + #{|T*| ≥ |T_obs|}) / (1 + B).
- **Monte Carlo:** B = 1,000,000 random sign-flips, with numpy `default_rng(seed=20261209)`. Episodes with d_e = 0 contribute nothing either way.
- **Significance level α = 0.05, two-sided.**

## Secondary test: exact McNemar, question level

- **Discordant counts:** b = questions System A right and MD-flat wrong; c = System A wrong and MD-flat right.
- **Test:** an exact two-sided binomial test of b against Binomial(b + c, 0.5).
- **Reported with b and c beside it, always.**
- **Its known bias, stated:** it treats the 355 questions as independent. They are not: questions from one episode share one memory state, so its p-value is optimistic.

## The claim rule (fixed now)

- **The primary test governs.** Where the two tests disagree, the more conservative one (the larger p) governs the claim.
- **Significant:** the governing p < 0.05. The note then says "the gap is statistically significant on this benchmark (two-sided, episode-level permutation test, p = …)".
- **Not significant:** the note says "the gap is **not established**: not statistically significant at 0.05 (two-sided, episode-level permutation test, p = …)". This uses the same words and the same prominence, as the first line under the headline.
- **No further tests.** No other test, statistic, α, sidedness or unit is tried after this. There is no subgroup testing (task type, family or block) unless the owner asks separately and it is declared first.
- **Limits stated with the result:**
  - 93 episodes is a small sample.
  - Significance on this benchmark says nothing about whether the gap generalises beyond it: other data, other models, other task types.
  - The episode set is not random: 5 sw exclusions and 2 pre-skips.
  - Only Cascade, Absence and Deletion were run.

## Script

It reads only the file above, prints b, c, T_obs, the McNemar p and the permutation p, and writes `sig-result.json`.
