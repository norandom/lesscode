# Task 111 · Located caller evidence

2026-12-12, following [110](task_110_handover.md) in the same context at
owner request. Foreground research with inline review. [R219](../docs/research/2026-12-12/02-located-discovery.md)
and the [gate](specs/responsibility-discovery/rd2-gate.md) preserve both attempts.

RD2 separated caller declarations, found the same-name wrapper missed by
native analysis and identified a possible field reader. It missed Click's
test through the package. RD3 linked five calls using the export witness.
The joint replay matched exactly. Both inventory controls passed and 24
selected behavioral cases passed in Docker. All specimens remained clean.

Status remains revise. Draft requirements await review. A bounded native
fidelity comparison with shadowing and ambiguous bindings is the next
research question. No implementation tasks or approvals.

Linux with no D: mount, 280 GiB free before the run. No build or target
cache. Added 21,049 bytes under rd111. Retained /tmp/rd110 for replay
with the three clean pins, manifests and release files (29,482,117 bytes).
Local only. Hosted CI unverified. Earlier status entries remain untouched.
