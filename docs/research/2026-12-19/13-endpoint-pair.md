# R428 · The reviewed artifact pair reproduced the real crossing

Written 2026-12-19 CET. Ran 15:25:46–15:26:26. Preregistered
[H-ULS-360](uls-endpoint-pair/protocol.md) at b8a5d04a following
[R427](12-portable-replay.md). Support the prebuilt crossing portion
of [D entry](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
for the frozen f4a083b1 native tree. The clean combined build remains
unproven there.

## Hypothesis and disproof

An operator can review the exact emitted JS launcher and TS handler
as a pair. A caller-only or receiver-only change outside its expected
two paths, a byte difference from the independently built historical
pair, an accepted substitution or an event disagreement defeats that
claim. Individual file approval cannot authorize a different pairing.

## Method and results

The [assembly](uls-endpoint-pair/prepare.py) uses the three successful
R427 builds, R426's six complete manifests and a new operator Git
commit. No output of the failed fourth compiler call enters the test.
In a fresh baseline copy replace exactly the launcher source and
verbatim copy from the caller arm and the TypeScript module and its
emit from the callee arm. This reproduced all 125 reviewed files of
the R426 combined build. Each separate substitution of the launcher,
handler emit or TypeScript source back to the baseline version failed
the review before the invocation.

The 89 non-build calls used 19.39 cumulative seconds. Six omitted
reviews refused. All 20 observed traces matched R426 byte for byte.
All isolated syntax and 19-test suite checks passed, even with no
receiver. The integrated comparison identified the changed receive
on all four compensating inputs despite equal downstream calls and
public results. The erroneous namespace kept the same exception.
The missing receiver and the handler changed after review withheld
the joint decision. Retain the structural gaps for import-only and
dynamic launches. An observed execution cannot independently turn
such a gap into a static binding.

## Reproduction and cost

Check [SHA256SUMS](uls-endpoint-pair/SHA256SUMS) and the
[archive](uls-endpoint-pair/results.tar.xz). The [runner](uls-endpoint-pair/live.sh)
assumes the R427 environment. To reconstruct it from saved outputs
use its stage and setup scripts and extract only the three completed
arms under F/crossing. Extract the prior review manifests under
F/crossing/authority/records. Set Z to the absolute directory holding
this runner, W to V/pair/crossing and K to W/kit. Execute live.sh
from the repository root with Bash. The replay compares the new
captures against the separate R426 archive in F/prior.

The 76 executable lines, 215,512 KiB disposable output and 41,508
archived bytes introduce no production dependency. The join is still
external to the native workflow. A real release must exercise the
installed implementation on the exact deliverable.
