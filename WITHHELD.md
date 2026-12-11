# WITHHELD: what this kit does not ship

Written for this kit. Nothing in this list is shipped. Hashes are sha256 of the file's bytes at the named as-run commit (`git show <commit>:<path>` in the private repository), so a later release of any file can be checked against this list. The run-side code is withheld for **both** arms, so this kit re-aggregates released verdicts; it does not run either arm (README).

As-run commits: `272c40dd` (r5), `ad733a39` (r6, r7), `2e9ce993` (r8), `afde05a7` (sw_044 rerun), `8483376d` (judge passes). See ASRUN.md. For `afde05a7` a sha is given only where the run records hold it; `not recorded` otherwise.

**What this inventory is, and is not.** It is partial by design:

- **named files with an individual sha256** (sections 1 and 3);
- **named files whose sha256 at one commit was not recorded** (marked "not recorded" in section 1);
- **three sets committed only by one aggregate digest each**, whose members are not listed: section 2 (10 files),
  section 4 (65 files) and section 5 (6,684 files).

A set digest lets the owner show later that a published set is the one withheld; it does not let a reader see what
is in it.

**Every hash in this file is sha256-based**, the set digests included; none uses git's SHA-1 blob ids. A set digest is
computed from the set's files at as-run commit `8483376d` as follows:

1. For each file, form one line: the lower-case hex sha256 of the file's raw bytes (the file's content, not a git
   object with its header), a tab, the file's path as stored in the repository (UTF-8, forward slashes, no leading
   `./`), and a newline (`<sha256 of the file's bytes>\t<path>\n`). Only files (blobs) are members; directories,
   submodules and symbolic links are not. A path may not contain a tab, a newline or a carriage return; none in these
   sets does.
2. Sort the lines **byte-wise, by path** (the path's UTF-8 bytes, not the whole line and not by locale).
3. The set digest is the sha256 of the sorted lines joined with nothing between them.

`tools/set_digest.py` implements this as a function, with a worked example on invented files in its docstring;
`tools/test_set_digest.py` checks that example. Its folder mode counts every regular file under the folder and skips
symbolic links, `.git` folders and submodules, so run it on a clean export of a commit (for example `git archive`),
where the regular files are exactly the commit's blobs. The same computation in shell, run in the private repository, is
`... | LC_ALL=C sort -t "$(printf '\t')" -k2,2 | shasum -a 256` over those lines. The members of sections 2 and 4 are
not listed, so a reader can check the recipe but not recompute these three digests; the owner can, from
`8483376d`.

The sha256 values for `meme/safeguard_rule.py` in section 1 are raw file digests. They differ from the exclusion
rule's `rule_sha256` fingerprint by design (see `EXCLUSION_RULE.md`, "Two different hashes").

## 1. Run-side files, withheld, with their sha256 at each as-run commit

| path | commit(s) | sha256 | reason |
|---|---|---|---|
| `meme/fence.py` | 272c40dd, ad733a39 | `c343f23b2ff5481bb6cd7569b74df8606a44de4e284e3e66a16411899cc9d72e` | run-side code |
| `meme/fence.py` | 2e9ce993, afde05a7, 8483376d | `4de5da6c032ebde3cdc8717cb8dfb2de0a5c423242b2a741548d17653c6383a3` | run-side code |
| `meme/run_slice.py` | 272c40dd | `8f208e97625d8897e641b6320a83ee2c33bd5ff6ed327129ee81f620da535b8f` | run-side code |
| `meme/run_slice.py` | ad733a39, 2e9ce993, afde05a7, 8483376d | `9565864397fc9a244682e3d7fdc5be77acb0c0cc6cd302416c7da8ab8da730f4` | run-side code |
| `meme/model_cli.py` | 272c40dd | `0591f3af01b5a3345e3097c23e897090e642ab0b77f25768724bfe392c3052c0` | run-side code |
| `meme/model_cli.py` | ad733a39, 2e9ce993 | `50cbebe9438137cb9f53523a9e07ff44083e079867765a8789fdb3031f36734c` | run-side code |
| `meme/model_cli.py` | afde05a7 | `1e6f1e3a8235ac56f8b88841d8653e983d331125d5dd54cd00b0cbeb3a326dd0` | run-side code |
| `meme/model_cli.py` | 8483376d | `d216ba1a5fde3e68399702b8282813c54ba24b515ef769a9defc5f476ea50445` | run-side code |
| `meme/reliance_label.py` | 272c40dd | `c784f20cd2470ebbf46b0b55e818000bc77af530080b41c62ea1f22602a5386c` | run-side code |
| `meme/reliance_label.py` | ad733a39, 2e9ce993, afde05a7 | `cdd125c766c2160a9b7b80f77d7299ef8d0823f34b479c292d62d550654f897e` | run-side code |
| `meme/reliance_label.py` | 8483376d | `f78c8067005985ef75d7cf1ee3712f498b4871b6c09ffacb37ef3b4720a43890` | run-side code |
| `meme/protected.py` | 272c40dd, ad733a39, 2e9ce993, afde05a7, 8483376d | `5da3296e5a791312ab29b1a8638c1a6008ccf20a85b3a012f44a1d5ae6d67d8c` | run-side code |
| `meme/mdflat.py` | 272c40dd | `627afe3e58758c1f4efc296b4cac347ba1592a56e6284a7d86aa0eb8a8e0bc68` | run-side code |
| `meme/mdflat.py` | ad733a39, 2e9ce993, afde05a7, 8483376d | `4db28a37005fb2543d34c8e158dfbfc8b08036995fab24ae6fe55379dc36350f` | run-side code |
| `meme/prompts/answer.md` | 272c40dd, ad733a39, 2e9ce993, afde05a7, 8483376d | `95e67262d721fd108daaca07b95aacd00dccdc5ea7a7c573775d8341c1afbea3` | run-side prompt |
| `meme/prompts/reliance_label.md` | 272c40dd, ad733a39, 2e9ce993, afde05a7, 8483376d | `aa3f3432104becf67215fcbf753f09e13c5797b5f6dc895933b5038c6b1c9f38` | run-side prompt |
| `meme/prompts/LOCK.json` | 272c40dd, ad733a39, 2e9ce993, afde05a7, 8483376d | `c96fb709e8c2ab22abb37591760ceab71cc3afae81b97bc6252086d138fb51e9` | run-side prompt lock |
| `meme/prompts/reader.md` | 272c40dd, ad733a39, 2e9ce993, 8483376d | `dd5f80a55bf5fb8ed25de318b8b369f4a63da00f98a159cbabf45da1e32bec84` | run-side prompt |
| `meme/prompts/reader.md` | afde05a7 | not recorded | run-side prompt |
| `meme/safeguard_rule.py` | 272c40dd | `7ddd9db060390cf28ff808d591567182d1dccf53f8b979591775d0abde12f64d` | run-side code (the exclusion rule; see EXCLUSION_RULE.md) |
| `meme/safeguard_rule.py` | ad733a39, 2e9ce993, afde05a7 | `fb1a9cd89e2efdd991d5151d780fbf99825172766c68640b12992bee7c45f853` | run-side code (the exclusion rule; see EXCLUSION_RULE.md) |
| `meme/safeguard_rule.py` | 8483376d | `fe5270b416b915e7f5c7f3ce77089038efc39483f30441c27a54f195dd11e030` | run-side code (the exclusion rule; see EXCLUSION_RULE.md) |
| `meme/frozen_cli.py` | 272c40dd, ad733a39, 2e9ce993, afde05a7, 8483376d | `19b948e131785677fb4b14ff788fb704f99751de1b22eb2069f5e2f7ccb8761d` | run-side code |
| `meme/run_manifest.py` | 272c40dd | `794c855cad1ae357c19a5feda9ea1c9e3e7e3e87f3c971f2c645bb7d3935ecb1` | run-side code |
| `meme/run_manifest.py` | ad733a39, 2e9ce993, afde05a7, 8483376d | `a6db8d2334c9364e4c247923b4ec2677b35404b31ce9c1e6f969d25b9e9673b8` | run-side code |
| `meme/judge_codex_template/config.toml` | 272c40dd, ad733a39, 2e9ce993, afde05a7, 8483376d | `68ff02f13b01cc9de66c8a3c81b77fc459879a338acdb00ea6928385337a31bd` | run-side configuration |
| `meme/reliance.py` | 272c40dd | `d567f03d4a652f9349c6ea7f1233b7571da1e8354b310b07559899b0bc5b8ded` | memory-system interface |
| `meme/reliance.py` | ad733a39, 2e9ce993, 8483376d | `2afa106038babdfc2b2ad07240213cd9d755e6140f90ccb3aba7257594b60392` | memory-system interface |
| `meme/reliance.py` | afde05a7 | not recorded | memory-system interface |
| `meme/oracle_standin.py` | 272c40dd, ad733a39, 2e9ce993, 8483376d | `00868671b6c170663611cb2bed89ddbe5126216a2e5ac91c50ee8e3ff4ccb39a` | memory-system interface |
| `meme/oracle_standin.py` | afde05a7 | not recorded | memory-system interface |
| `meme/fence_proof.sh` | 272c40dd, ad733a39, 2e9ce993, 8483376d | `ee226a1996889433bbe4e70e4bad7084379c631af1e297d6e83ad4210ee25538` | local operator script; not part of any counted run |
| `meme/fence_proof.sh` | afde05a7 | not recorded | local operator script; not part of any counted run |

## 2. Memory-system interface and operator diagnostics (as-run commit 8483376d), committed as one set

**10 files** under `meme/`: the memory-system interface (the adapter, the tool-mode answer path and its prompt, and the
system's tool shim) and six operator diagnostic scripts. They are not enumerated, since their names describe internal
layout rather than the method. One digest stands for the set:

- set digest (recipe above) over those 10 paths = `5e0e1463909d93084b15c3750517b8f71b141fffc0999eb46146e351b8be2ea7`

## 3. Judge-side code and pin files, withheld in full (no redacted copy ships)

| path | commit | sha256 | reason |
|---|---|---|---|
| `meme/judge.py` | 272c40dd | `f4197bf26e2638d11532aade63ef7bec41b1dee30c0cfb47e1e865fb224c9534` | judge driver |
| `meme/judge.py` | ad733a39, 2e9ce993, afde05a7 | `2292505dd306d59ee398f65e671a1db87f6c004198e73011b29da630228e101e` | judge driver |
| `meme/judge.py` | 8483376d | `c56208f4596f02a37d56b1bc23f3687dd2d2b911f473dcbf3f4ba28d734a93af` | judge driver (the three non-G1 scoring passes, p1, p2-rescore and sw044-correction, ran from this commit; the G1 regeneration's judge commit is not recorded) |
| `meme/judge_input.py` | 272c40dd, ad733a39, 2e9ce993, afde05a7 | `39fee7814d35a7a779d125b5458e65cb85666c22a02ece98735223405eefc0f3` | judge input builder |
| `meme/judge_input.py` | 8483376d | `00caecbac1fbe33aa6267393004207ffe1f8f522cb1540261d4b60a4d5b32369` | judge input builder (the three non-G1 scoring passes, p1, p2-rescore and sw044-correction, ran from this commit; the G1 regeneration's judge commit is not recorded) |
| `meme/judge_prompts/SHA256.json` | 8483376d (same in every commit's record) | `a2600775c4d53c557afd4808b11d3b4cea46fa0b30f9ed1964f239fe18d68ea1` | internal pin file; replaced by `meme/judge_prompts/MANIFEST.json` |
| `meme/mdflat_prompts/SHA256.json` | 8483376d (same in every commit's record) | `79d1d4ba3da5fbdc1b90b2c28db38581eecf8820df41ac44e2928e37daa7939d` | internal pin file; replaced by `meme/mdflat_prompts/MANIFEST.json` |

## 4. Development reports and tests under `meme/` (as-run commit 8483376d), committed as one set

**65 files**: development reports, evidence and replay manifests from development, and the test suite. Not memory-system
code, not used by any counted run, and not enumerated. One digest stands for the set:

- set digest (recipe above) over those 65 paths = `d97c36be62d1f1c7fc9c05a2cec5624c13e84bba60050e1288e9639ca724cbae`

## 5. Everything outside `meme/`

**6684 files** of commit 8483376d lie outside `meme/` (the memory system itself and the rest of its
repository). They are withheld in full and **not enumerated here**, since the list would publish the private
repository's layout. One digest stands for the set:

- set digest (recipe above) over those 6684 paths = `2c0f6a1d7c12176fc74ae8c6b9a2da3ea1e1f58be8ee3d3e07514fc0a3287393`

The owner can reproduce it from the private repository at 8483376d.
