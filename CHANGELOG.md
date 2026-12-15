# Changelog

This file covers the scoring kit and its dataset (per-question verdicts and answer hashes). Nothing in either is edited
silently after publication. Any correction becomes a new version (1.0.1, and so on) with a dated entry here saying what
changed and why.

## 1.0.2 (15 Dec 2026)

Corrects how the 1.0.1 entry below described Seokwon Jung's review, at his request.

1.0.1 said he "confirmed the replication was run correctly". He did not, and could not: the run-side code of both arms
is withheld, so no reviewer outside this project can check the run itself. What he checked was the benchmark side,
namely the episode file, the judge and MD-flat prompts, and the scoring rule, and found them consistent with MEME. The
wording below now says that. The error was ours, not his.

No figure, verdict, hash or published record changes in this version.

## 1.0.1 (14 Dec 2026)

Corrections following review by Seokwon Jung, an author of the benchmark, who found the benchmark-side setup
consistent with MEME and raised two points. With thanks for both.

- **Relation to MEME v3 restated.** 1.0.0 described the flat baseline as no longer collapsing on dependency reasoning
  as reported in v3. That misdescribed the original, which already reports that a stronger internal LLM partially
  closes the gap (v3, Table 4: MD-flat with Opus 4.7 internal reaches 0.80 / 0.32 / 0.60 on Deletion / Cascade /
  Absence with Sonnet 4 answering). Our run is consistent with that finding and extends it rather than departing from
  it, and the note's section 4 now says so.
- **Reading-cost basis stated, and its mechanism identified.** The token figures are per ingestion call, not per
  session, which 1.0.0 did not say. The difference between the arms is driven by the number of model rounds each
  ingestion loop takes: the flat arm took three rounds on 2,774 of its 2,969 ingestion calls (mean 2.92), our reader
  one on 3,320 of 3,332 (mean 1.00), and each round resends the context. The two arms create almost the same cache,
  4.5k against 4.3k tokens per call; the flat arm reads it back about six times as much, 9.5k against 1.6k. Uncached
  input is negligible in both. `data/tokens.jsonl` is added to the dataset so the comparison can be recomputed
  rather than taken on trust: 10,631 rows, one per model call, allow-list fields only.
- **Prompt-lock claim narrowed.** 1.0.0 said both arms used the same locked prompts. The four task prompts were
  locked byte for byte and checked at run start; the CLI's own default system prompt was present in both arms,
  identical and unmodified, and sits outside that lock. It was deliberately not replaced, because replacing it would
  have introduced unlocked text into both arms.
- **Second rubric mismatch added.** Episode pl_022 (after:3, Deletion) is an identical answer across arms judged
  differently, in the opposite direction to sw_001. The two cancel, and no reported figure changes. Found by the
  benchmark's authors.
- **Date corrected.** The MEME v3 citation said submitted 27 Nov 2026; v3 is dated 30 Nov 2026.

No scored verdict, answer hash or accuracy figure changes in this version.

## 1.0.0 (12 Dec 2026)

First public release: the scoring kit and the dataset, accompanying the replication note.

Known limitation, listed for 1.1: `tools/render_release.py` assumes exactly one release block per file. Given a file
with two blocks naming different kit commits, it rewrites both with the first commit and exits 0, instead of refusing.
The documented commands on the two shipped files are not affected: they preserve every byte, including the card's
commit.
