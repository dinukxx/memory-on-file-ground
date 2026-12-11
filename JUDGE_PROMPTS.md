# Judge prompts: the files, and our account of their use in each scoring pass

The judge prompts are `meme/judge_prompts/*.txt`, MEME's own prompts taken byte for byte from MEME-public
(`code/eval/judge.py` at `c34f44be`; see THIRD_PARTY.md). Their sha256 values are listed in
`meme/judge_prompts/MANIFEST.json`.

**What a reader can check here:** the shipped prompt files against `MANIFEST.json`, and against MEME-public at
`c34f44be`. **What a reader cannot check:** the per-pass account below. It is our reading of the pass manifests and
call logs, which are not published, so it is a statement, not evidence. By that reading, all four scoring passes used
the prompts **unchanged**:

| pass | scoring_pass label in the dataset | judge code | prompts recorded in the pass manifest |
|---|---|---|---|
| pass 1 (the counted reference) | `p1` | 8483376d | equal, all 7, to `MANIFEST.json` and to the shipped files |
| rescore | `p2-rescore` | 8483376d | equal, all 7 |
| sw_044 correction | `sw044-correction` | 8483376d | equal, all 7 |
| G1 regeneration (its own population) | `g1-regen` | not recorded in its manifest | equal, all 7 |

In each pass every judge call's logged `prompt_sha256` is one of these seven (four distinct prompts were used: the three
task types run, Cascade, Absence and Deletion, route to four of the seven).

| file | sha256 |
|---|---|
| `BEFORE_COMMON_PROMPT.txt` | `d67a6fc9da67cc0376243c6bbd5ce4083be64a327ceb4dabab599a6984aad144` |
| `CASCADE_D_PROMPT.txt` | `8e99c1c14607eecdfa744bf28b15276306458bc4a1f24ec56d9c2f458751c95c` |
| `CASCADE_U_PROMPT.txt` | `c54e7dc391e16f3d7e7923d867cec71b932a8183491a6993dcf000725e6ba290` |
| `DELETION_PROMPT.txt` | `70c958da96946ecc0551daaee49a0d92c12bab6a51fe6a5c3f612243ea062f15` |
| `EXACT_PROMPT.txt` | `23b87a97a57e1c83868b7839c116f2d090ef1868d9d258cdb3fa41d3e3fe035a` |
| `MULTIHOP_PROMPT.txt` | `b7da0ef3c647c8a7e9df7a91ee260466b0f3582348cbb7b4361718d90216dbf5` |
| `MULTIPLE_UPDATE_PROMPT.txt` | `563d7592e46a938fc79aca8cb95d07bbbe860b613b2144ed1766b4c79dcc0af2` |

Judge model, from the four pass manifests: `gpt-5.6-terra`, reasoning effort `low`, run through the Codex CLI. This is
the model requested; there is no served-model field. It is not MEME's own judge model (a GPT-4o pipeline).
