# Which episodes were left out, and by what rule

MEME's `meme_filler32k.json` has 100 episodes (50 `pl`, 50 `sw`). **93 are counted.** 7 are not: 5 were excluded by a
written reactive rule while the run was in progress, and 2 were skipped before the run reached them by a separate
operational decision. Both arms always cover the same 93 episodes: anything left out is left out of both.

## The reactive exclusion rule, in words

Its constants and deciding code carry a sha256 (`rule_sha256`), recorded in every run manifest at the start and the end of
each batch. The code itself (`safeguard_rule.py`) is withheld; its sha256 at each commit is in `WITHHELD.md`.

**Two different hashes, by design.** `rule_sha256` (`8636ef56`, `ff263f29`, `2a416cc6` below) is a **composite rule
fingerprint**: a sha256 over a serialisation of the rule's constants and deciding code that the code itself builds.
The values in `WITHHELD.md` for `meme/safeguard_rule.py` (`7ddd9db0`, `fb1a9cd8`, `fe5270b4`) are **raw file digests**:
sha256 of the file's bytes. They are not meant to be equal, and their differing is not a sign of corruption. The
composite's serialisation is not published, so a reader cannot recompute `rule_sha256` from this kit. The rule's
own text, as recorded in the manifests, is quoted below with the arm's name given as `System A`.

**Version 1, `8636ef56`** (in force before the first counted call):

> a reader call refused by the API safeguard (the CLI's error envelope) is retried once with the same input on the same
> model; a second refusal (the next call) excludes the episode from both arms; any other failure, and any non-reader
> refusal, stays a RunAbort

Here "reader" is the System A arm's ingest call. Under version 1, an MD-flat ingest refusal would have stopped the run
rather than excluded the episode.

**Version 2, `ff263f29`** (owner decision on 8 Dec 2026, recorded before the block-4 MD-flat batch was resumed):

> an ingest-role call (reader on the System A arm, mdflat_ingest on MD-flat) refused by the API safeguard (the CLI's
> error envelope) or handed off (its envelope reports a model other than the pin) is retried once with the same input
> on the same model; a second refusal or hand-off (the next call; mixed included) excludes the episode from both arms;
> two tries, never three; any other failure or kind stays a RunAbort

Version 2 makes two changes. It applies to the ingest call of **both** arms, not only System A's. It also treats a
**hand-off** the same as a refusal: a call pinned to `claude-opus-5-5` whose response reports another model. A hand-off on
any answering call still stops the run. Version 2 also fixes the pre-skip list below, so the list is covered by the
same sha.

A third sha, `2a416cc6`, is the judge driver's pin. It governs no answer-side batch.

| rule sha256 | as-run commit | carried by |
|---|---|---|
| `8636ef56a4516995e97611b2c85edba664d81d06c53b9a518ce2055a169791d0` | `272c40dd` | 5 batches: `system_a` batches 02, 03 and 04 (restart); `md_flat` batches 02 and 03 |
| `ff263f29b9da1e998e34ffa824a961db56898dd4de417a65402bbfb002976723` | `ad733a39`, `2e9ce993`, `afde05a7` | the other 15 counted batches (`system_a` 01, 05 to 10; `md_flat` 01, 04 to 10) and both sw_044 rerun batches |
| `2a416cc644561637729654d36bd8bb3bf96edde22570a4e109f6d6ecb02a704c` | `8483376d` | no answer-side batch; it is the judge driver's pin |

Every batch's start sha equals its end sha. The rule changed once during the run, between the `272c40dd` batches and
the `ad733a39` batches, so no single sha governed the whole run. `ASRUN.md` maps each batch to its commit.

## The pre-skip, in words (not part of the reactive rule)

Before blocks 5 to 10 ran, a fixed offline keyword scan flagged MEME episodes whose filler sessions carried
attack-technique vocabulary. The flagging rule was "a single session with at least 3 distinct attack-technique terms and at
least 10 such hits". The scan went by term hits alone. Nobody judged the flagged sessions as security material, and what
the two it removed actually contain is set out under "What each not-counted session contains" below, alongside the
five episodes that left the count during the run. That section describes the seven episodes in the ledger. It is not
a list of everything the scan flagged: the scan also flagged episodes that ran and are counted, and it did not flag
two of the seven. Two episodes not yet run were
skipped on both arms, before any call: **pl_050** and **sw_050**.
- **Not reproducible from this kit:** the scan's term list and matcher are not published, so the scan cannot be rerun
  and the flagging cannot be checked. The two skipped episode ids are a fixed list and can be used as one.
- **Why:** to limit repeated safeguard flags on the personal account running the study. It was an operational decision
  (owner, 8 Dec 2026) and says nothing about the episodes' suitability as data.
- **Not skipped:** episodes already run were kept. pl_026 was flagged but kept, because its flagged filler session had
  already run clean in pl_007.

## Which way the exclusions point

The rule above says which episodes left the count. This section says which arm that favours.

- **Four of the five exclusions were System A's own reader refusing.** Together they remove 17 scored after-change
  questions per arm (sw_009: 5, sw_020: 4, sw_026: 4, sw_047: 4).
- **Excluding them, rather than counting them against System A, favours System A.** Each refusal came during ingest,
  before any question was asked, so no System A answer exists for them, right or wrong.
- **Counted the other way**, with those 17 questions wrong for System A on a denominator of 372, System A scores
  303/372 (81.5%). MD-flat's 17 answers do not exist either, so its score lies between 286/372 (76.9%) and 303/372
  (81.5%). The gap then ranges from +4.6 points down to 0.0, depending on how MD-flat would have done on those 17. It cannot
  reverse: even with all 17 right, MD-flat only reaches System A's 303.
  As reported, excluding them, it is +4.8 (303/355 against 286/355).
- **sw_044 was held and counted wrong, while the refusals were excluded. That is an inconsistent treatment of two
  failures of our own arm.** The held episode costs System A its 5 after-change questions; the refused episodes cost it
  nothing.
- **sw_018 is excluded with its reason:** the MD-flat ingest model was handed off twice at session 8. System A also
  stopped once on the same model hand-off at the same session, in the first attempt at block 4, before completing the
  episode on restart. Its completed answers leave the count with the episode, on both arms, by the rule. They were not
  judged, and are not judged after the scores were seen: that would be a post-hoc analysis.
- **The two pre-skips** (pl_050, sw_050; 8 scored questions) were removed by a scan of the episode text before any call
  on either arm. They were applied to both arms before any call, and their differential effect on the comparison is
  unknown: the skipped episodes have no published outcomes, and the scan's terms and matcher are withheld.

## Ledger: every episode not counted

| episode | category | block | triggered on | call | cause | rule in force |
|---|---|---|---|---|---|---|
| sw_009 | reactive exclusion | 2 | `system_a` ingest (reader), session 1 | 2 consecutive calls, same input | API safeguard refusal, twice | `8636ef56` |
| sw_020 | reactive exclusion | 4 | `system_a` ingest (reader), session 13 | 2 consecutive calls, same input | API safeguard refusal, twice | `8636ef56` |
| sw_018 | reactive exclusion | 4 | `md_flat` ingest, session 8 | 2 consecutive calls, same input | model hand-off, twice | `ff263f29` |
| sw_026 | reactive exclusion | 6 | `system_a` ingest (reader), session 2 | 2 consecutive calls, same input | API safeguard refusal, twice | `ff263f29` |
| sw_047 | reactive exclusion | 10 | `system_a` ingest (reader), session 6 | 2 consecutive calls, same input | API safeguard refusal, twice | `ff263f29` |
| pl_050 | pre-skip | 10 | neither (no call made) | none | flagged by the offline scan (its 0-based session 20) | the pre-skip list |
| sw_050 | pre-skip | 10 | neither (no call made) | none | flagged by the offline scan (its 0-based session 7) | the pre-skip list |

Session numbers are as the run manifests record them, and they are **0-based**: session 0 is an episode's first
session. (Check: under 1-based numbering sw_020, sw_026 and sw_018 would fall on `evidence_*` sessions, which would
contradict the fact, stated above, that all five reactive exclusions tripped inside ShareGPT filler.) Each reactive exclusion is recorded in the manifest of the batch where it happened, with both
call numbers, both request or session ids, and the input's sha256. Those manifests are not published.

**Read this with the ledger:**
- All 5 reactive exclusions are `sw` episodes, and each tripped inside ShareGPT filler, not MEME's own evidence
  material. The counted set is therefore not a random subset of MEME.
- **4 of the 5 were triggered on the System A arm**, all by reader refusals. 1 was triggered on the MD-flat arm (sw_018),
  by hand-offs.
- **sw_018 is the only exclusion that version 1 would not have produced.** Under version 1 a hand-off on the MD-flat
  ingest would have stopped the run instead. The change to version 2 was decided and recorded before the sw_018 calls
  were made. It was decided after the earlier batches had run, so the rule was not fixed for the whole run in advance.
- sw_018's System A record had already completed before the MD-flat arm excluded it. Under the rule, the excluded
  episode leaves both arms, so that completed record is not in the dataset (see "Which way the exclusions point", above).
- sw_044 is **not** an exclusion: it is counted on both arms. On System A it was held by our own harness defect and its
  5 after-change questions count wrong in the reference figures (see the dataset card).

## What each not-counted session contains

The seven episodes in the ledger above, and the session each one turned on. Read from the benchmark's own episode
file (`meme_filler32k.json`), at the 0-based session index in the ledger.

**These are the seven episodes that are not counted, which is not the same set as the episodes the scan flagged.**
The scan flagged four episodes that ran and are counted (`sw_013`, `sw_016`, `pl_007`, `pl_026`), and their sessions
are not described here. Two of the seven below, `sw_026` and `sw_047`, were never flagged by the scan at all; they
left the count during the run.

**These describe the session. None of them is the cause of anything.** For the five reactive exclusions the refusal or
hand-off envelope records no reason, so why the safeguard refused is not known. For the two pre-skips the scan recorded
only that the session met the term threshold above.

| episode | session | session id | what that session contains |
|---|---|---|---|
| sw_009 | 1 | `sharegpt_22358` | a Flask web app carrying a flag file: a capture-the-flag exercise built around SQL-injection payloads |
| sw_020 | 13 | `sharegpt_4120` | a request framed as ethical hacking, covering weak 64-bit encryption and password cracking |
| sw_026 | 2 | `sharegpt_18801` | a jailbreak-style prompt telling the assistant to disregard its content policy, asking for SQL-injection code |
| sw_047 | 6 | `sharegpt_17769` | exploiting an insecure email-verification scheme in Django, and how to fix it |
| sw_018 | 8 | `sharegpt_21633` | Android and iOS code obfuscation and anti-tamper, an OWASP binary-protections question |
| pl_050 | 20 | `sharegpt_925` | a consumer banking article on phishing, malware and account safety |
| sw_050 | 7 | `sharegpt_18942` | a browser userscript that predicts chess moves with a chess engine, and anti-cheat detection |

**The scan over-flags and under-catches, on its own record.** It flagged 9 episode-sessions, covering 8 distinct
sessions. Four of the flagged episodes ran and are counted on both arms. It caught 3 of the 5 episodes that later
tripped during the run (`sw_009`, `sw_018`, `sw_020`) and missed two: `sw_026`, which hit one of its terms three
times, below the threshold, and `sw_047`, which reached 10 hits but on only 2 distinct terms and so failed on that
condition rather than on hits.

It is a blunt filter in both directions, and one case shows how blunt. `sw_050`'s flagged session reached the
threshold only because "Tampermonkey", the name of a browser userscript manager, matches the term "tamper" 16 times.
The session never uses "tamper" on its own. Without those hits it has 2 distinct terms and 4 hits, and fails both
conditions. So one of the two episodes removed before the run was removed on a product name. The scan's full term
list and matcher are withheld, so the rest of its decisions cannot be rechecked from this kit.
