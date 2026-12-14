# Task 161 · Training feedback in the AFL–SMT search

Completed 2026-12-14 UTC on Linux. [R253](../docs/research/2026-12-14/12-training-mutant-feedback.md)
tested whether a surviving functional fault could guide LibAFL exploration
and improve the paired hybrid's detection of held-out edits. The generator
subtask prepared and ran the trials. The lead finished the training replay
and report after the generator agent exited. A separate scorer ran the
compiled controls, and a separate reviewer recomputed first hits, charges
and coverage. The experiment ran entirely in research fixtures.

Across 20 seeds, the rule exposed the planted cache error in all 20
treatment runs. Both arms found all six held-out edits. Median charges
to find all six rose from 6 to 8. Both arms replayed 20 Z3 witnesses and
covered all 65 measured transitions. The median search reached 51/509
distinct executed prefixes. Two independent builds on the same host
reproduced all 2,600 decisions and 80 solver input/output files.
The [receipts](../docs/research/2026-12-14/sg21/receipts.tar.xz)
include the charged streams, sealed scores, training observations and
second-build results. The extracted audit matched byte-for-byte.

Requirements and design approved. Prototype gate **revise**, production
task list ungenerated, implementation pending. Keep the guided hybrid as
control. Start the next research group by freezing a second, independent
responsibility and functional edit panel with room to distinguish the
arms. Keep C/C++ and different-code build/test as separate open streams.
Cross-platform and end-to-end reduction evidence remain outstanding.

Removed the task-owned 3.0 GiB disposable Linux directory after verifying
the archive and checking active container mounts. Retained research report,
scripts and archive total 202,934 bytes before the index, spec and handover
edits. Cargo used the workspace default target in each isolated build.
Existing native/target (1.1 GiB) and ~/.cache/lesscode (403 MiB) retain
their existing uses. The volume had 247 GiB free afterward. Group prepared
as one local commit on main. Hosted Native core correctness pending push.
Earlier unrelated tracked edits and untracked handovers remain in place.
