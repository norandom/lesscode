# R414 · Both protected repairs match, native history is absent

- Written 2026-12-18 at 21:54 CET. Setup began 21:50:38, project runs ended 21:53:05, audit replay passed 21:53:08.
- Preregistered [H-ULS-343](uls-native-protection/protocol.md) follows [R413](82-native-attempts.md).
- [Group B](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates) remains at revise for 4.1 and 5.1–5.4. C's 6.1–6.3 remain open.

## Decision and hypothesis

Stop using externally reconstructed mutation histories as the route to
a protected ordinary decision. Both current repairs restored the actual
ordered states and passed their tests. The standalone run command has
no link to the original refusal or intervening failure. An external
comparison can supply those links. It cannot confer that authority on
record or guard.

The changed hypothesis from R413 was that native attempts on the actual
missed inputs would identify the alternative and establish a repair
chain. Require unchanged callers and divergent actual workers, reference
and equivalent agreement, two failing attempts, a repaired state and
refusal of stale history. Missing native links falsify the chain claim.

## Frozen inputs and method

[Reproduction](uls-native-protection/README.md) uses 4f8f4934 and fresh
copies of the MIT distributions from [R409](78-missed-input-repair.md).
Use its exact additional test, code edits, conditional namesake import,
profiling and Inspector adapters. R409 supplies independent outcomes for
the original suites and the protected cases. Each equivalent edit uses
R406's transformation. R413's installed tools were mounted read-only.
No installs, model calls, solver queries or setup corrections.

Before dispatch, derive both Python files from imports, the package
re-export and the class declaration. Use native module edges for both
JS files. Check the reviewed conditional constructor and retain both
choices. Run the test in the native disposable copy. Match its actual
test, caller, provider, hashes, states, invocation and outcome. Check
the planned mutant separately. Keep the runner's automatic second test
after a baseline failure distinct from the deliberate intervening edit.

## Evidence and limits

| Target | Reference and equivalent | Alternate and first fault | Intervening edit | Repair |
| --- | --- | --- | --- | --- |
| Python | Seek index 1 | Index 0 | Index 2 | Index 1 |
| JavaScript | Occupied with undefined | Missing head | Null head, still missing occupancy | Occupied with undefined |

[Native outputs, raw workers and report](uls-native-protection/results.tar.xz)
cover 12 runs and 30 test invocations. Six failing runs withheld
mutant 1 and recorded both actual baseline failures. Six passing runs
killed mutant 1 and rechecked the restored copy. The external verifier
rejected 48 changed inputs and four wrong history links. Both possible
providers executed under the same test bytes. The two results disagree,
so a single observed dispatch cannot support a complete verdict.

The added scripts total 251 lines and 12,434 bytes. Reuse includes
the R413 launcher, R409 fixture and R406 observers. Raw output used
438,562 bytes including directory metadata, archive 18,196 bytes and
scratch 52,768 KiB outside the reused tools. No product additions.

## COBESY check

This mechanism uses reviewed call patterns, an explicit environment
choice and known observer positions. The JS assertion checks undefined
occupancy independently of the lossy null in serialized values. The
auditor verifies previously captured commands and reconstructs links
from their ordering. No ordinary command authenticates that external
history. Missing worker events are rejected by the auditor. They do
not drive the native decision. A general producer needs to retain
unknown providers before observing only one and make missing effects
binding on the actual check. Use that boundary for any future change.
Keep the native SG56 and legacy history mechanisms intact.
