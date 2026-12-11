<!-- REDACTED COPY (written for this kit). Original: SW044-CORRECTION-PREREGISTRATION-20261209-ADDENDUM-1.md, sha256 25b9b4dfb32e8c85bff4b04f4db6c12ea8ebdc5c15f4b7cc6861408a8f0ed7bd. Written 9 Dec 2026, before any rerun call, per its own heading. Internal pointers (record paths, record ids, internal file paths, work-item labels, an internal project reference) were removed entirely, with no marker: 1 in this copy, each taking only its own clause. Every other removal from the original is a marked [REDACTED: reason]. One substitution, which is not a removal: every occurrence of the arm's own name was replaced with `System A`, uniformly throughout. Nothing else was edited except one [NOTE: ...] added after the title (the authors'-account note). Redactions: {"internal operational detail": 1}. Substitutions: {"System A": 1}. -->

# sw_044 correction, addendum 1 (9 Dec 2026, before any rerun call)

[NOTE: added for this release, not in the original. Every check, count and verification this document reports from withheld code, logs, run records or reviews, including each Codex check, is the authors' account; a reader of this kit cannot verify it, because those records are withheld.]

This supplements `SW044-CORRECTION-PREREGISTRATION-20261209.md` (sha256 1e972409aee910a0575a307f0e65d6df0b0c56783b02e7821ce4021a5eb658b1) and does not edit it.

1. **Code lineage: two differences, not one.**
   - The original sw_044 (both arms) ran in block 9's r6 folders on **ad733a39**.
   - The rerun runs on **2e9ce993 (r8) plus the parse fix**.
   - Both diffs are recorded with the result: ad733a39..2e9ce993, and the fix commit's own diff.
   - The other 92 episodes stay on their original code (272c40dd, ad733a39 or 2e9ce993, by block).
2. **Reliance (G6).**
   - The System A rerun runs with `--reliance`, as in the counted run.
   - Its swaps and plants are labelled with the same locked label prompt (aa3f3432…), in one small label pass.
   - The G6 figures stay **as run**: 462/501 swaps and 184/184 plants, with the completeness flag unresolved.
   - The rerun's reliance results are reported **beside** those figures, never merged into them.
3. **Judge admission.**
   - Before the first rerun call, it is shown at zero calls that judge code 8483376d admits a record written by 2e9ce993 plus the fix: a judge dry run over a fixture or a test.
   - If the fix records the dropped prose in the record, that admission is shown with it. If it cannot be admitted without a judge change, stop and report.
4. **One judge pass and one label pass**, each a single invocation over both arms' new sw_044 folders. Cap = dry run. [REDACTED: internal operational detail]
5. **Corrected figure, restated.** The figure is pass 1 with sw_044 replaced on both arms by the new judged results. Every other item is unchanged. The denominator stays 355 per arm.
