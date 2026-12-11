# Third-party material

Parts of this kit are taken or derived from **MEME-public**, the code of the MEME benchmark by Seokwon Jung,
Alexander Rubinstein, Arnas Uselis, Sangdoo Yun and Seong Joon Oh (arXiv:2605.12477), at
`https://github.com/SeokwonJung-Jay/MEME-public`, commit `c34f44be3a99078e9fb2afeb355abd6325083333`.

That code is under the MIT licence. Its notice is reproduced in full in `third_party/MEME-public/LICENSE`
(sha256 `247b5de7aa12ee533beed0c9d5641873faacaaf0224f719c8f7b27e692b44fd4`; by our account byte-identical to the file
at that commit, which a reader can check against the public repository; the upstream file is not shipped here, so it
cannot be checked offline) and begins:

    MIT License

    Copyright (c) 2026 The MEME Authors

The notice applies to the files below to the extent they contain MEME-public material.

## Taken byte for byte

By our account, each file below is byte for byte the text at the named place in MEME-public at that commit. A reader
can check this against the public repository; the upstream source is not shipped in this kit.

| File in this kit | From (MEME-public @ c34f44be) |
|---|---|
| `meme/judge_prompts/BEFORE_COMMON_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.BEFORE_COMMON_PROMPT` |
| `meme/judge_prompts/CASCADE_D_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.CASCADE_D_PROMPT` |
| `meme/judge_prompts/CASCADE_U_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.CASCADE_U_PROMPT` |
| `meme/judge_prompts/DELETION_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.DELETION_PROMPT` |
| `meme/judge_prompts/EXACT_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.EXACT_PROMPT` |
| `meme/judge_prompts/MULTIHOP_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.MULTIHOP_PROMPT` |
| `meme/judge_prompts/MULTIPLE_UPDATE_PROMPT.txt` | `code/eval/judge.py` `LLMJudge.MULTIPLE_UPDATE_PROMPT` |
| `meme/mdflat_prompts/ingest.txt` | `code/agents/md_file.py` `INGEST_PROMPT` |
| `meme/mdflat_prompts/retrieve_system.txt` | `code/agents/md_file.py` (the retrieve system line) |
| `meme/mdflat_prompts/retrieve_user.txt` | `code/agents/md_file.py` (the retrieve prompt) |

The sha256 and source of each are listed in `meme/judge_prompts/MANIFEST.json` and `meme/mdflat_prompts/MANIFEST.json`.

The few-shot example inside `BEFORE_COMMON_PROMPT.txt` is MEME's own published text, kept byte-identical. Any
coincidence between that example and gold values or answers is theirs, not a leak of ours.

## Derived (ported logic; our code, following theirs)

| File in this kit | What follows MEME-public |
|---|---|
| `tools/score_dataset.py` | the same after-change scoring rule, applied to the dataset rows |

## Not included

MEME's episode file is **not** included in any quantity. `fetch/fetch_episodes.py` downloads it from the authors'
own dataset (`https://huggingface.co/datasets/meme-benchmark/MEME`, revision
`7d02962893e7274cd76405b537516ecb824dfc9f`, CC BY 4.0) and verifies its sha256.
