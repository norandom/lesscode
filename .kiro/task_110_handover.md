# Task 110 · Responsibility discovery

2026-12-12, after [109](task_109_handover.md). One foreground research
task on main. Start with the [brief](specs/responsibility-discovery/brief.md)
and [R218](../docs/research/2026-12-12/01-responsibility-discovery.md).

The native call receipt narrowed review to 4 of 45 Click files and 5 of
14 ItsDangerous files. It merged two convert callers and missed both
exports. Omitting signer.py produced no warning. Separate analysis located
a write, and changing scan roots recovered import evidence. Four selected
upstream cases passed in Docker. The joint probe replay matched exactly.
Review was inline. Neither repository changed.

**Revise.** Requirements await owner review. Next investigate whether
source ranges, field reads and package-aware import evidence recover the
missing obligations under the [revised question](specs/responsibility-discovery/research.md).
No implementation plan, production changes, compression trial or approval.

Native Linux, no D: mount, 280 GiB free at start, no local target or build.
Retained 10,432 bytes of probe and evidence under R218's rd110 directory.
The 26,541,708-byte temporary /tmp/rd110 holds clean source pins, downloaded
archives and the extracted core for local replay. No isolated build cache.
The 24 pre-existing status entries matched index bytes. Left untouched.
Local only alongside the previous unpushed commit. Hosted CI unverified.
