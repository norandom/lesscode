# R317 · The same error hid a changed argument

**Retain the ordered observations and the separate declaration and load
checks. Revise the design.** All five builds passed 19 upstream tests
each. A changed launcher delivered a different name to the real handler
before the same exception. A second handler printed the right UUID
from different bytes. The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#compiler-and-crossing)
keeps the ordinary workflow and independent JavaScript admission open.

- Written 2026-12-17 at 16:12 UTC. Completed on Linux x64, live calls
  16:10:07–16:10:45 UTC the same day. Archive replay at 16:10 UTC.
- H-ULS-235 follows [R304](../2026-12-16/15-real-command-boundary.md)
  and [R307](../2026-12-16/18-build-and-execution.md). Preregistered
  [protocol](uls-admission/protocol.md) at 4522ce0, controller at
  505128f. [Requirements](../../../.kiro/specs/unified-language-support/requirements.md)
  4.1–4.2, 4.4, 5.2–5.4, 7.1–7.3 and 9.6. No phase change.

## Hypothesis and falsification

At test time the project's compiler can identify the relevant body,
test calls and expected emitted handler without a reviewer joining
paths and hashes by hand. A namesake selected by spelling, a retained
test link after rebinding, an undetected substitution or a changed
argument hidden by a matching error would defeat this proposal.

## Frozen inputs and method

Use the [replay kit](uls-admission/README.md), [hashes](uls-admission/freeze.sha256)
and [population](../2026-12-16/uls-d/inputs.sha256). Lesscode 90b5d76
supplied the prior scripts. The protocol records the excluded worktree
digest. The MIT uuid v11.0.5 archive at 46ada3cbc4acdc907dd6924eaedcc2c53dc6095a
includes 39 source files, tests, package bin, build scripts and configs.
Use the ESM build with TypeScript 5.0.4, Node 24.22.1 and the locked
type packages. Each arm starts clean. The checker adds a virtual
duplicate of the implementation to the 38 roots. It follows the
emitted handler back to the authored file, resolves call aliases and
compares implementation locations. The observer records the loaded
handler digest before inserting its two observations. Direct, plain
and instrumented executions use the same fixed inputs. Python uuid5
and the known rejection supply independent public expectations.

## Evidence and results

The [raw records](uls-admission/results.tar.xz) and [audit](uls-admission/audit.txt)
show that the call at uuid-bin.ts line 77 and 18 calls in v35.test.ts
resolved to v5.ts line 19. Changing only the import in the checker
selected other.ts and left zero matching tests. The compiler recognized
the type-only star export and emitted no types.js edge for it. The
existing structural parser's rejection remains unresolved.

| Launcher | Different public results out of five | Different argument with unchanged error |
| --- | ---: | ---: |
| Original, awaited import, restored original | 0 each | 0 each |
| Trim all arguments | 3 | 0 |
| Trim name alone | 1 | 1 |

For the last row, the name lost both spaces before the call. The
namespace retained both spaces around DNS. Both versions consumed
the arguments, printed nothing, threw TypeError with message
`Invalid UUID` and exited 1. The repeated traces agreed. A computed
import was left unresolved. Removing the handler prevented launch.
Appending a newline changed the observed digest from daa130ca to
9095c4df while the nominal output stayed identical.

The five builds, 145 component and paired invocations, three missing
controls, six compiler inspections and one substitution used 160
top-level Node commands against 180. No retries. Two audits agreed.
The isolated directory including tools and replay occupied under
230 MiB. The four new executable files total 157 physical lines.
Charging the two changed runner lines and one generated edit again
gives 160 against 180, plus 144 reused lines and the nine-line
container wrapper. Even before replay instructions this exceeds the
284-line earlier harness by 29 lines with the wrapper included.
The 21 shell lines in the replay guide bring the inclusive total
to 334. Counting them as new support gives 181, one above the cap.
The prior and new investigations cover different controls. No
compression, production changes, new dependencies or adoption.

## Limits and decision

The test leads are static. Only the handler bytes before instrumentation
were matched at runtime. The launcher recognizer is specific to the
reviewed literal forms. The compiler and runner share source and compiler
assumptions. The Python oracle checks outputs independently. This
does not establish general discovery, the complete loaded test set,
receiver semantics, independent JS coverage, publication or any solver
claim. The changed name is visible at the crossing, with no persistent
state after exit. Preserve this distinction in the [provisional design](../../../.kiro/specs/unified-language-support/design.md#mixed-components).
The [dependency review](../../../.kiro/specs/unified-language-support/remaining-work.md#javascript-dependency-decision)
is separate from these results.

## COBESY check

Compare the two trace4 event files for base and name, then inspect
rebound.json and changed.events separately. Each observation can fail
independently. The negative controls and added support remain visible.
