# R419 · A repeated runtime choice leaves the other provider possible

- Written 2026-12-19 at 10:16 CET, executed 10:11:46–10:16:38 CET.
- Completed, preregistered [H-ULS-349](uls-dispatch/protocol.md)
  at 7a5e3408. Follows [R418](03-direct-effects.md).
- [Group B 2.3](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
  for 4.2, 5.3 and 9.7.

## Decision and disproof

Proceed with withholding conclusions on unresolved dispatch and
propagating the gap to dependent observations. Each sample executed
one provider. The same project and call reached a different provider
under the challenge on every target. A unique static choice, complete
agreement after just one choice, changed source between choices or
failure to preserve independent evidence would disprove this result.

## Inputs and replay

Use R418's own project fixtures and toolchain identities, with the
[conditional selection](uls-dispatch/dispatch.py) applied before
execution. Discovery uses the fe3869d6 evaluator. The Rust replay uses
the 2.2 boundary in eed6e912 with the proposed 2.3 extensions in the
[archive](uls-dispatch/results.tar.xz). The project source derives
solely from committed fixtures. Verify the [digests](uls-dispatch/SHA256SUMS).
Export v as in R418 and T as the absolute R418 kit directory. Reuse
the R418 setup. From this kit run

```sh
python3 -B dispatch.py sample again other
python3 -B dispatch.py report > "$v/dispatch.json"
```

The runner passes OTHER=1 only to the project test in the separate
challenge. It keeps both candidates, the same command, toolchain,
call position and complete source population in all three executions.
Each capture checks its own build and actual test entry. To replay
offline in disposable eed6e912 source, use the archived effects.rs
and effect_replay.rs at the R418 locations and conditional-effects.json
under native/adapters/fixtures. This is dispatch.json with explicit
empty unsupported lists for the reviewed direct operations. Run
locked nextest on the library with the filter `test(effect_replay)`.

## Results and limitations

Python and both JS-family controls chose the module at runtime.
Java selected an implementation through an interface. The declaration
in the interface remains a name candidate alongside both concrete
definitions. Rust selected a function value. Fifteen discovery calls
and fifteen tests each exercised a single arm. The two ordinary samples
on every project wrote 1 before denial. Each challenge left the later
read at 0. No second choice was supplied to the sample reader. All
six native checks passed, including adjacent swaps, deletions, a
difference surviving a gap and a mixed set of fifteen comparisons.

The initial offline report assumed equal inventory digests across
isolated directories. The inventory includes its canonical root.
Retained the first script and the three distinct snapshots per language.
Corrected the report to verify each actual project file and its hash
against the corresponding manifest and require identical complete
relative path and digest maps across the three copies. No project retry
or relaxed source check. This leaves directory-dependent behavior outside
the claim.

The trial added 84 lines of harness over R418. Project scratch grew
from 128,852 to 151,992 KiB, compressed evidence adds 35,652 bytes.
No new installation, solver, release qualification or general dispatch
claim. Both observer trust and the closed control bounds of R418 remain.
