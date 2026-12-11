# Changelog

This file covers the scoring kit and its dataset (per-question verdicts and answer hashes). Nothing in either is edited
silently after publication. Any correction becomes a new version (1.0.1, and so on) with a dated entry here saying what
changed and why.

## 1.0.0 (12 Dec 2026)

First public release: the scoring kit and the dataset, accompanying the replication note.

Known limitation, listed for 1.1: `tools/render_release.py` assumes exactly one release block per file. Given a file
with two blocks naming different kit commits, it rewrites both with the first commit and exits 0, instead of refusing.
The documented commands on the two shipped files are not affected: they preserve every byte, including the card's
commit.
