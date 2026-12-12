# Task 114 · Flask seed trial and proposed v2.4.0 design

2026-12-12 after [113](task_113_handover.md), foreground with inline review.
The owner approved targeting a combined v2.4.0 release. [R222](../docs/research/2026-12-12/05-flask-seeds.md)
and [the gate](specs/responsibility-discovery/rd8-gate.md) support review
of the [Python-first design](specs/responsibility-discovery/design.md).

A disposable Rust example found eight direct sites across two Flask
seeds without caller lines. Two earlier misses remain recorded. In a
disposable copy the manual static-serving candidate removed 53/171 lines
including 33 string lines. All 283 selected cases passed on each side.
A fault bypassing the blueprint override failed as expected. No upstream
adoption, type validation, production command, tag or release.

Next obtain review of the proposed requirements and design before planning
implementation. Keep task approval and hosted signing separate. No push
or hosted CI for the local commits. Latest published version remains 2.3.0.

Linux, no D: mount, 279 GiB free on the workspace and 264 GiB Docker free
before setup. Removed lesscode-rd114 and lesscode-flask114 including the
339 MiB target, 81 MiB Cargo cache and 3.4 MiB trial copy. Retained
31,176 bytes under rd114 and 32,084,135 bytes in /tmp/rd110 for replay.
Existing 24 working tree entries untouched. Rust 1.100.0 research only.
