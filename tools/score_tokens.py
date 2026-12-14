#!/usr/bin/env python3
"""Recompute the replication note's reading-cost figures from the published token records.

    python3 tools/score_tokens.py path/to/tokens.jsonl

Reads nothing but that file. Standard library only.

The note reports input tokens per *model call*, where "input tokens" is the sum of
uncached input, cache creation and cache read. An ingestion call may take several model
rounds internally and each round resends the context, which is what `model_rounds`
records; that count, not the size of the session text, is what separates the two arms.
"""
import json
import statistics as st
import sys


def mean(g, k):
    return st.mean([r[k] for r in g])


def main(path):
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]

    def sel(arm, kind):
        return [r for r in rows if r["arm"] == arm and r["kind"] == kind]

    groups = (
        ("System A, reader (writes to memory)", sel("system_a", "reader"), 1),
        ("MD-flat, ingest (maintains the notes file)", sel("md_flat", "mdflat_ingest"), 3),
        ("MD-flat, retrieve", sel("md_flat", "mdflat_retrieve"), None),
        ("System A, answer", sel("system_a", "answer"), None),
        ("MD-flat, answer", sel("md_flat", "answer"), None),
    )

    for name, g, modal in groups:
        if not g:
            continue
        rd = [r["model_rounds"] for r in g if r["model_rounds"] is not None]
        print(f"{name}")
        print(f"  calls                 {len(g):>8,}")
        print(f"  mean input tokens     {mean(g, 'input_tokens_total'):>8,.0f}")
        if rd:
            line = f"  mean model rounds     {st.mean(rd):>8.2f}"
            if modal is not None:
                at = sum(1 for r in g if r["model_rounds"] == modal)
                line += f"   ({at:,} of {len(g):,} at {modal})"
            print(line)
        print(f"    of which cache creation {mean(g, 'cache_creation_input_tokens'):>6,.0f}")
        print(f"    of which cache read     {mean(g, 'cache_read_input_tokens'):>6,.0f}")
        print(f"    of which uncached       {mean(g, 'input_tokens_uncached'):>6,.1f}")
        print()

    a = sel("system_a", "reader")
    m = sel("md_flat", "mdflat_ingest")
    if a and m:
        r = mean(m, "input_tokens_total") / mean(a, "input_tokens_total")
        print(f"ratio, MD-flat ingest to System A reader: {r:.2f}")

    print(f"\n{len(rows):,} call records, "
          f"{len({r['run'] for r in rows})} runs, "
          f"{len({r['episode_id'] for r in rows if r.get('episode_id')})} episodes")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
