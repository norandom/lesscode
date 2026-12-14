# R274 · A late successful check could not replace an interrupted retry

**Keep the product gate at revise.** A Rust invoker validated the reply
pair through an external checker and retained the newer pending selection
when an older successful check finished late. The next test can change the
target without changing the invoker. This is a local publication result.

## Hypothesis and falsification

The [protocol](sg42/protocol.md) froze the controls before execution.
Continuing [R273](32-rust-reply-lifecycle.md), test whether the same
invoker can allocate the attempt, run both commands and publish a binding
only for the still-selected attempt. Any wrong publication, revival of a
previous success, clean refusal or missed prior control defeats the claim.
The [gate review](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#invoker-result--2026-12-14)
applies [§5.1 and §10](../../../.kiro/specs/solver-guided-reduction/requirements.md#10-validate-the-observable-effect-boundary).

## Frozen inputs and method

MIT lesscode 8e1e3e9ffcb596555d98f7c453b1e94ff45f745e supplied the
SG40 and corrected SG41 controls. Local unrelated changes were excluded.
The SG39 setup recovered 5447a31 and 0b4af29 from the pinned SG38 bundle.
The SG20 Linux image, Rust 1.98.1, SG22 lock, lesscode-core 2.5.1, nextest,
parser wheels and Z3 4.8.12 were unchanged. No sampling. Two hours and
two harness repairs, 900 seconds per check and ten seconds per solver call.

The [Rust invoker](sg42/invoke.rs) reads a trusted local request. It
creates a fresh 128-bit identifier, replaces the selection under a file
lock and launches the declared producer. It checks the raw inventory,
retains the bytes across validation, compares them again, checks the
verdict and revisions, stamps the receipts and writes the bound bundle.
Only a locked comparison against the same starting selection permits
publication by rename. A losing attempt can leave diagnostic files on
disk. They are ineligible without the matching external selection.

The [reply commands](sg42/reply.py) still use Python to collect the native
check, rebuild from Git, interpret the Rust model and call the Rust replay
verifier. The [interleaving driver](sg42/interleave.py) paused an actual
success after validation, began another invocation, terminated it before
the producer ran, then released the older process. The two invocations
did not write the project checkout concurrently. The harness also changed
the solver answer before validation and withheld Z3 for a real failed retry.

## Results and limitations

Written 2026-12-14 at 21:54 CET. Setup began at 21:50:11. The first
two checks ran 21:51:40–21:53:12. The adverse batch and matrix ran
21:53:27–21:54:55. Fresh archive verification finished at 21:54:58.
This exploratory test used six distinct starts. Two published clean
successes with the ordinary tests and fault checks intact. Both and the
paused older run matched all 399 histories per side and returned bounded
UNSAT. The older process could only write a private bundle. Its publication
failed as superseded. The interrupted process left just the new selection.
Record and guard refused the prior success. The altered solver answer
and missing solver both left their selections incomplete.

The clean entry matched the released ledger. The full 16-case matrix,
repeat, six malformed sets, two additional replay probes, five extra
trees, four extra decisions and the three calendar checks held. The first
collection failed because SG40's scope list included the unused replay.py.
Restoring the original file to the measured inventory let collection and
audit finish. No execution outcome was changed. The [archive](sg42/receipts.tar.xz)
includes that failure, command evidence, private bundle and transitions.
SHA-256 is `91125b56b65d7eeff3928f3c65283fa467f3cd66640dac00b1ae6af46e5fb362`.

The existing five-file repair retained 2,001 to 1,995 tokens (−0.30%)
and 1,591 to 1,588 nodes (−0.19%). New production delta is zero.
Research added 189 physical Rust, 198 Python and 91 shell lines. Separate
scope receipts group three Rust binaries, 13 Python modules, the 40-file
CLI and both five-file specimen arms. Only execution crosses the processes.
Kiro 1.1.0 measured four new sources at +188 statements and +265 lines
with zero errors or warnings. The full baseline had 631 errors and four
parse failures. Shell lacks a measurement pack.

From the root use [run.sh](sg42/run.sh) with TRIAL set to a new absolute
path under ~/.cache/lesscode. [verify.sh](sg42/verify.sh) takes a new
absolute extraction path as its argument. Execution used individual
stages. This test assumes trusted request files, commands and local
storage. It covers process interruption at one point, without power loss,
concurrent project writes, historical ledger entries or hostile producers.
The shared invocation path still depends on Linux tools. Test an existing
Java oracle before inferring any target independence.
