<!-- REDACTED COPY (written for this kit). Original: G1-REPRODUCTION-PREREGISTRATION-20261209.md, sha256 ab91f0309e8a488c64e1cfef472dcc7ed2cdc3e5f2d43839c4fef8d96600e4f7. Written 9 Dec 2026, before any judge call on the full run, per its own heading. Internal pointers (record paths, record ids, internal file paths, work-item labels, an internal project reference) were removed entirely, with no marker: 3 in this copy, each taking only its own clause. Every other removal from the original is a marked [REDACTED: reason]. One substitution, which is not a removal: every occurrence of the arm's own name was replaced with `System A`, uniformly throughout. Nothing else was edited except two appended [NOTE: ...] lines: one after the title (the authors'-account note) and one after the seed string. Redactions: {"account detail": 1, "internal work-item label": 1, "the seed contains an internal project identifier, so the seed itself is withheld.": 1}. Substitutions: {"System A": 1}. -->

# MEME G1 reproduction: preregistration (9 Dec 2026, written before any judge call on the full run)

[NOTE: added for this release, not in the original. Every check, count and verification this document reports from withheld code, logs, run records or reviews, including each Codex check, is the authors' account; a reader of this kit cannot verify it, because those records are withheld.]

Owner decision, 9 Dec 2026 09:28 NZDT ("send it"):
G1 for the MEME result is met "the modified way": (1) rescore the stored answers from the repo through the locked judge prompts,
with no generation; (2) regenerate one or two blocks and check the answers hold. Not a full second run.

State when this was written: no full-run judging, labelling or scoring exists. The only earlier scores are the 6 Dec slice-1 judging
(old block 1, now superseded) and the [REDACTED: internal work-item label] method runs. None of them is an input below.

## 1. Which blocks are regenerated (fixed rule, no score-derived input)

- Candidates: blocks 2 to 10. Block 1 is ineligible because its old slice was scored on 6 Dec.
- Seed string: [REDACTED: the seed contains an internal project identifier, so the seed itself is withheld.]
  [NOTE: added for this release. The seed is unchanged from the original and is not restated here, because one of its
  terms is an internal project identifier. The consequence is stated plainly: a reader of this kit cannot recompute the
  digest below from the seed, and so cannot check the block selection end to end. The digest, the rule and the result
  are as written on 9 Dec 2026 and are unchanged. The seed was not rewritten to remove the identifier, because the
  digest of a rewritten seed would not be the digest this preregistration committed to.]
- Digest: sha256 = `d9436fa3f31ffbf0a134311432f1070b602d76f1ef406d8196e4b7a497f67596`.
- Rule: read the digest byte by byte; each byte b names block `[2..10][b mod 9]`; take the first two distinct blocks.
- **Result: blocks 3 and 6.** Block 3 is regenerated first. [REDACTED: account detail], block 3 alone
  is the "one block" case and that is reported as such.

## 2. How a regenerated block is run

Both arms, fresh folders, the same code commit, frozen CLI, model pins, exclusion rule and guard exclusions as the counted block-1
rerun (r8). The same episodes as the counted block, minus the counted exclusions (union over both arms) and the pre-skips. A new
refusal in a regenerated block is reported; it does not change the counted N.

## 3. What "the answers hold" means (fixed now)

Judged with the same locked judge prompts, rubric and Codex pin as the counted run, blind to which run a record came from.
For each arm, over the regenerated blocks' episodes that completed in both runs:

- (a) per-arm accuracy, regenerated vs counted, differs by at most **0.10** absolute;
- (b) the sign of the System A minus MD-flat difference is the same in both runs, unless the counted difference on these
  blocks is within 0.05 of zero (then (b) is reported, not tested);
- (c) item-level agreement (same judge verdict on the same question) is reported per arm, with no threshold.

Holds = (a) on both arms and (b). Anything else is reported as "did not hold", with the numbers.

## 4. The rescore

Every counted record on both arms is judged a second time, from the stored records and call logs in the repo, through the locked
prompts, with no generation. Reported: verdict agreement with the first pass per arm, and per-arm accuracy from each pass.

## 5. What G1 means for this result

For the MEME result, G1 = rescore of all counted records plus regeneration of blocks 3 and 6, on the owner's decision of
9 Dec 2026. It is not a full independent second run.
