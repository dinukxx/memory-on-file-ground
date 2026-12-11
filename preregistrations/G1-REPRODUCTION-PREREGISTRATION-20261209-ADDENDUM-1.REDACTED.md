<!-- REDACTED COPY (written for this kit). Original: G1-REPRODUCTION-PREREGISTRATION-20261209-ADDENDUM-1.md, sha256 6ffe7cab26fdbdbe4f14e68254b47d76d272f1c6b71d6b9e1677c5fe648ef2c5. Written 9 Dec 2026 20:44 NZDT, before any regeneration call, per its own heading. Internal pointers (record paths, record ids, internal file paths, work-item labels, an internal project reference) were removed entirely, with no marker: 3 in this copy, each taking only its own clause. Every other removal from the original is a marked [REDACTED: reason]. One substitution, which is not a removal: every occurrence of the arm's own name was replaced with `System A`, uniformly throughout. Nothing else was edited except one [NOTE: ...] added after the title (the authors'-account note). Redactions: {"internal operational detail": 1}. Substitutions: {"System A": 2}. -->

# G1 preregistration, addendum 1 (9 Dec 2026 20:44 NZDT, before any regeneration call and before any regenerated score)

[NOTE: added for this release, not in the original. Every check, count and verification this document reports from withheld code, logs, run records or reviews, including each Codex check, is the authors' account; a reader of this kit cannot verify it, because those records are withheld.]

This addendum supplements `G1-REPRODUCTION-PREREGISTRATION-20261209.md` (sha256 ab91f0309e8a488c64e1cfef472dcc7ed2cdc3e5f2d43839c4fef8d96600e4f7) and does not edit it. It fixes the choices the preregistration left open.

Pass 1 of the counted judging has already been computed and seen by the orchestrator. Every choice below is therefore written down now, before any regenerated record exists.

1. **The counted reference** for tests (a) and (b) is judge **pass 1** (judged.json sha256 488bd5fa…), not the p2 rescore. P2 is reported only under section 4, as rescore agreement.
2. **Comparison set:** per arm, the episodes of blocks 3 and 6 that completed in both the counted run and the regeneration.
   - "Completed" means a record exists and is not held. A held episode in either run leaves the set, and that is reported.
   - Episodes:
     - block 3: pl_011–015, sw_011–015;
     - block 6: pl_026–030, sw_027–030.
     - sw_026 is a counted exclusion and is not regenerated.
   - These lists were checked against pass 1's judged.json on both arms and are equal.
   - Accuracy in (a) and (b) is over these questions, counted the same way as pass 1.
3. **Regeneration judging:** one `meme.judge slice` invocation, both arms' regenerated folders together, the same judge model (gpt-5.6-terra), effort low, the pinned Codex binary and the locked prompts.
   - The cap is the judge dry run's expected calls on those folders, run before the first call.
   - There is one pass and no rescore of the regeneration.
   - [REDACTED: internal operational detail]
4. **Code difference, stated:**
   - Counted block 3 came from the r5 folders and block 6 from the r6 folders.
   - The regeneration uses the r8 code clone (2e9ce993, rule ff263f29, guard exclusions 9e593025), as preregistration section 2 says.
   - The result note states this difference.
5. **Generation:** driver (a copy of the r8 driver: same pins and checks, folder suffix 20261209g1). Caps are its zero-call dry runs + 2: b3 System A 382, b3 mdflat 362, b6 System A 362, b6 mdflat 344. Block 3 runs first.
