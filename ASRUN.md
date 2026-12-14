# ASRUN: which code ran which batch

Written for this kit. The code itself is withheld (`WITHHELD.md`); this file only maps each counted batch to the commit
of the private repository that ran it. Commits are given by short sha. The arms are `system_a` and `md_flat`.

By our account, for each batch the driver pinned its code commit and refused to start unless the code clone was at
exactly that commit with a clean tracked tree, checked before every batch. A reader of this kit cannot verify that
check, because the driver code and its logs are withheld; this file is the authors' account of the mapping.

| commit | driver run | batches |
|---|---|---|
| `272c40dd` | r5 | `system_a` 02, 03, 04 (04 is the one automatic restart after a model-mismatch stop); `md_flat` 02, 03. 5 batches. |
| `ad733a39` | r6, and r7 (r7 ran from the r6 clone) | `system_a` 05, 06, 07, 08, 09, 10; `md_flat` 04, 05, 06, 07, 08, 09, 10 (10 is the restart after a home-guard stop). 13 batches. |
| `2e9ce993` | r8 | `system_a` 01 and `md_flat` 01. 2 batches. |
| `2e9ce993` | G1 regeneration | blocks 3 and 6 again, both arms (`g1-regen` rows; a separate population, not counted). 4 batches, rule `ff263f29`. |
| `afde05a7` | sw_044 rerun | `system_a` and `md_flat`, episode sw_044 only. 2 batches. Not an ancestor of `8483376d`. |
| `8483376d` | judge | the three non-G1 scoring passes (`p1`, `p2-rescore`, `sw044-correction`). The G1 regeneration's judge pass (`g1-regen`) has no judge commit in its manifest. |

That is 20 counted batches (10 per arm) plus the 2 sw_044 rerun batches. Stopped attempts that were restarted are not
counted.

The exclusion-rule sha carried by each batch, and the order in which the rule changed, are in `EXCLUSION_RULE.md`.
Judge prompts and model: `JUDGE_PROMPTS.md`.

## How the model was called (added in 1.0.1)

Both arms reached the model through the same CLI wrapper, invoked the same way, so nothing below distinguishes the
arms. It is recorded because the reading-cost comparison is only meaningful if the harness adds the same thing to
both sides, and 1.0.0 did not state it.

Every call ran `claude -p` with:

- `--tools ""`, so no tool definitions were supplied to either arm. Neither arm's token count includes a tool schema.
- `--mcp-config` pointing at an empty configuration, with `--strict-mcp-config`, so no MCP server was attached.
- `--setting-sources local`, run from a folder holding no settings, so no project or user settings were loaded.
- `--safe-mode` and `--disable-slash-commands`.

The CLI's own default system prompt was not replaced. This was deliberate: replacing it would have introduced prompt
text sitting outside the lock described below, on both arms. It was therefore present, identical and unmodified, on
every call of both arms, and it is part of the per-call input token counts in the dataset's `data/tokens.jsonl`.
Being identical across arms it does not affect the ratio between them, but it does mean the absolute per-call figures
are not the cost of the memory work alone.

What the prompt lock covered: four task prompts (`answer.md`, `answer_tool.md`, `reader.md`, `reliance_label.md`)
were hashed and checked at run start. The CLI's default system prompt is not one of them and was not under that
lock. The note's wording was narrowed in 1.0.1 accordingly.

Token basis: the figures reported in the note are per model call, not per session. An ingestion call may take several
model rounds internally, and each round resends the context; `model_rounds` in `data/tokens.jsonl` is that count per
call, and `input_tokens_total` is the sum of uncached input, cache creation and cache read for the whole call.
