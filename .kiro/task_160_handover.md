# Task 160 · Coupled LibAFL exploration and SMT checking

Completed 2026-12-14 UTC. [R251](../docs/research/2026-12-14/10-hybrid-reply-search.md)
ran 320 searches, two retry bounds, 20 seeds and eight arms on the real
guide adapter. Z3 returned 300 concrete search inputs, all replayed.
Guided LibAFL and the guided hybrid reached every large attempt/event
cell in every seed. Both found 6/6 held-out faults; uniform search also
found all six. The simple queue/map reproduced all 6,080 matched proposals.
Keep the coverage-driven mutation policy as a measured candidate. The
LibAFL production dependency and added larger-scope fault yield remain
unestablished.

[R252](../docs/research/2026-12-14/11-hybrid-guard-transfer.md) projected
the corpus onto the historical refactor. The five-event encoding covered
four of six guard inputs. Z3 supplied two missing cases. The original and
refactored adapter records agreed across 92 histories. Seven of the 30
adverse record changes were invisible to an admission-only model. Including
rejection route explained all 30 on this batch. The scorer’s initial JSON
key-order mismatch and the overbroad Boolean prediction are recorded.

The [generated design](specs/solver-guided-reduction/design.md) is provisional.
Design approval and production tasks remain pending; gate **revise**.
Next unresolved decisions concern a disjoint surviving-training-mutant
objective, independent real-code transfer and cross-platform reproduction.
Keep the existing C/C++ and different-code streams open. The active import,
earlier 24 tracked edits and local handovers remain in place. Hosted CI
pending push.

The archived results passed extraction checks. A second full run on the
same host reproduced the input streams, observations, solver results and
scores. Used Cargo workspace defaults in native Linux containers. Removed
each 1.6 GiB disposable experiment at the same path after verification;
existing native/target (1.1 GiB) and ~/.cache/lesscode (403 MiB) remain
available for their existing uses. The volume had 248 GiB free afterward.
The two reports, scripts, lock, summaries and archive add 408,509 bytes
before the index, spec, roadmap and handover edits.
