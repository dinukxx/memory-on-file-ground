<!-- REDACTED COPY (written for this kit). Original: SW044-CORRECTION-PREREGISTRATION-20261209.md, sha256 1e972409aee910a0575a307f0e65d6df0b0c56783b02e7821ce4021a5eb658b1. Written 9 Dec 2026, before any rerun call, per its own heading. Internal pointers (record paths, record ids, internal file paths, work-item labels, an internal project reference) were removed entirely, with no marker: 4 in this copy, each taking only its own clause. Every other removal from the original is a marked [REDACTED: reason]. One substitution, which is not a removal: every occurrence of the arm's own name was replaced with `System A`, uniformly throughout. Nothing else was edited except two appended [NOTE: ...] lines: one after the title (the authors'-account note) and one after a written-in time stamp. Redactions: {"account detail (a usage-limit stop condition)": 1, "credential step": 1, "internal code reference": 2, "internal work item": 1}. Substitutions: {"System A": 6}. -->

# sw_044 correction: preregistration (9 Dec 2026, written before any rerun call)

[NOTE: added for this release, not in the original. Every check, count and verification this document reports from withheld code, logs, run records or reviews, including each Codex check, is the authors' account; a reader of this kit cannot verify it, because those records are withheld.]

**Owner decision.** 9 Dec 2026 22:52 NZDT [NOTE: this time was written from an offset clock; the file's recorded time is 2026-12-09T09:39:06Z], by voice: "run the both sides and say the reason is actually they got... the test failed because of a system problem". The rerun was not under way before this note; no rerun call has been made.

## 1. The reason, stated as what it is

In the counted run, episode sw_044 was held on the System A arm at reader session 5. Its five after-change questions are counted wrong, under the owner's held rule.

The hold was caused by **a defect in our own harness code**. Our reader's reply had a line of prose before a fenced JSON object. Our strict parser ([REDACTED: internal code reference]) accepts only a bare object or a reply that is wholly one fence, so it raised [REDACTED: internal code reference] and the episode was held.

This is our bug. It is not a failure of the memory, not MEME's, and not the model's. The MD-flat arm completed sw_044.

## 2. What runs

- **Episode sw_044 only**, on **both arms**, fresh folders. MD-flat is rerun too, although it completed first time, so the two arms are treated the same.
- **Order.** The reader fix lands first, narrow and scoped to the parse path. Codex checks it. Only then does the rerun start; without the fix our arm would crash again.
- **Code.** Exactly the counted block-1 rerun's code (r8 clone, 2e9ce993) plus the parse-path fix, applied as a single change on top of 2e9ce993. It is not the later lane head, so the exclusion rule stays ff263f29. The one code difference from r8 is the parse path, and its diff is recorded.
- **Conditions.** The same frozen conditions as r8: frozen CLI, model pins (reader claude-opus-5-5, answers claude-sonnet-5-5), the per-call pinned-model check, guard exclusions 9e593025, the ignore list, the [REDACTED: credential step] before each arm, System A with `--reliance` and MD-flat with `--exclusions-from` the new System A manifest, cap = dry run + 2, and one auto-restart per arm.
- **Judging.** One `meme.judge slice` pass over both arms' new sw_044 folders, on the counted judge code (8483376d). Same model, effort, Codex pin and locked prompts as pass 1. Cap from its dry run.

## 3. How the corrected figure is formed

- Start from pass 1, the counted reference.
- For sw_044 only, on both arms, the new judged results replace the old ones. On System A these were the 5 held questions counted wrong; on MD-flat, its judged sw_044 questions.
- Every other episode stays exactly as judged in pass 1. Both arms keep the same 355-question denominator.

## 4. What is reported: four numbers, never two

| | System A | MD-flat |
|---|---|---|
| As run (counted) | 303 of 355 | 286 of 355 |
| Corrected (sw_044 rerun on both arms) | x of 355 | y of 355 |

Each corrected figure is reported with:
- the reason (section 1);
- the code difference: **92 episodes ran on the pre-fix code; sw_044 ran on the fixed code**, a parse-path change only;
- sw_044's own before and after results per arm.

**The headline stays the as-run figure** (303 and 286 of 355) unless the owner says otherwise.

## 5. The outcome is accepted either way

The rerun may not help:
- the five System A questions can still come out wrong;
- MD-flat's sw_044 can come out better or worse than before;
- our arm can hit a new hold or refusal, which is then reported as it is.

Whatever comes out is reported in the same terms as above. Nothing is rerun again to improve it.

## 6. Stop conditions

- [REDACTED: internal work item] finds a different cause, or Codex's check finds the fix is not narrow: stop and report to the owner before any call.
- [REDACTED: account detail (a usage-limit stop condition)]
