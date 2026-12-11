<!-- REDACTED COPY (written for this kit). Original: SW044-CORRECTION-PREREGISTRATION-20261209-ADDENDUM-2.md, sha256 5d5e56a76739f7e560e389884d63ddda4ee70e644d8c9e7da65a9e0bde719b16. Written 10 Dec 2026, before any rerun call, per its own heading. Internal pointers (record paths, record ids, internal file paths, work-item labels, an internal project reference) were removed entirely, with no marker: 10 in this copy, each taking only its own clause. Every other removal from the original is a marked [REDACTED: reason]. One substitution, which is not a removal: every occurrence of the arm's own name was replaced with `System A`, uniformly throughout. Nothing else was edited except one [NOTE: ...] added after the title (the authors'-account note). Redactions: {"account detail (usage level at the time)": 1, "development commit id": 1, "function name in a withheld module": 1, "internal code reference": 2}. Substitutions: {"System A": 1}. -->

# sw_044 correction: preregistration ADDENDUM 2 (10 Dec 2026, written before any rerun call)

[NOTE: added for this release, not in the original. Every check, count and verification this document reports from withheld code, logs, run records or reviews, including each Codex check, is the authors' account; a reader of this kit cannot verify it, because those records are withheld.]

Supplements `SW044-CORRECTION-PREREGISTRATION-20261209.md` (1e972409) and `-ADDENDUM-1.md` (25b9b4df). Nothing in them is withdrawn.

## 1. The fix that runs

- **Fix commit:** [REDACTED: development commit id] (squashed).
- **Rerun code:** 2e9ce993 plus that commit, cherry-picked as `afde05a761fdec687e17fc18a72b8258d02c0a2a`.
- **Pins:** rule ff263f29 and guard exclusions 9e593025 unchanged. Reader and answer prompts unchanged (dd5f80a5, 95e67262).
- **Superseded:** the commits named while the fix was in progress are not run.

## 2. What the code difference is

The preregistration (§2 line 17 and §4 line 36) describes a "parse-path change only". The final change is broader than the first shape, and is stated here in full:

- **Strict path.** Byte-identical to 2e9ce993. Codex verified this. It still accepts `NaN` and repeated keys, as the counted runs did.
- **Lenient path.** New. Rule v2.1:
  - one object or fence on whole lines, with no indentation;
  - outside it, ASCII prose words only (letters, space, newline, `' -`, `. , : ; ! ? ( )`);
  - no JSON literal, compared on letters only;
  - strict decode;
  - any failure is a refusal.
- **[REDACTED: internal code reference].** New call-attribution guards. They run **only when the lenient path is taken**, that is, when outside text is non-empty. A strict reply passes through `read` exactly as before.

## 3. The gate

Seven Codex checks were run. The last verified 4 of 5:
- the grammar and the independent reference;
- the strict path;
- the stored differential (only sw_044 session 5 of 2,043 changes);
- the patch, pins and zero-call judge admission.

**One contradiction stays open. It is low and tamper-only.** A prior call number of 401 digits raises `OverflowError` instead of the normal refusal.
- **Ruling:** the attribution guarantee covers call numbers as the production counter emits them: integers well inside float range. The contradiction is reported as open, not fixed. The fix commit is not changed, because a change would void the check that just ran.
- **Reasoning:**
  - The case cannot arise in a run. Across 10,555 rows in 35 run folders, every `n` is an integer, unique within its file, and every success has exit 0.
  - If it did arise, it annotates nothing, and [REDACTED: function name in a withheld module] holds the episode, as Codex observed for the analogous `TypeError`.
  - It cannot move a figure.

## 4. Zero-call checks done before the first call

1. **Real-log replay.** On the staged tree, [REDACTED: internal code reference] ran with a stand-in transport that returned the stored b09 rows, with the real b09 log rows before sw_044 as prior history.
   - Sessions 0–4 returned their operations (1, 0, 0, 0, 5) with no note and no refusal.
   - Session 5 returned `[]` with the 78-character note on its own row (n=285) only.
2. **Dry runs.** Caps are unchanged: System A 41, MD-flat 39, run at +2.
[REDACTED: account detail (usage level at the time)]

## 5. Stated in advance

- **A fresh reply is generated.**
  - If the reader again puts prose outside the object, and that prose is inside the closed set, the episode continues.
  - If the prose falls outside the set (a digit, a quote, a curly apostrophe or any non-ASCII), the episode is **held again**, and that is reported as it is.
  - Rule v2.1 is narrow by design, which makes a repeat hold more likely than under the first shape. That is accepted.
- **Nothing is rerun to improve the outcome** (preregistration §5).
- **The result note's code-difference section** states all three parts in §2 above, plus the open item.
