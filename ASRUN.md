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
