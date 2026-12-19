# R429 · Four matching source lists still leave the original workflow open

**Revise.** The installed engine refused the TypeScript selection and
the Java helper report picked the iterator's method. Stop using a
last-definition table as helper evidence. No production or release
gate opened. Retain the constructor and import routes as candidates.

Written 2026-12-19 from 17:59 CET. Candidate ran 17:55:25–17:57:37 CET,
followed by offline audits through 17:58:33. Completed with negative
results. Preregistered [H-ULS-362](uls-original-scope/protocol.md) at
04d008d3 after [qualification](../../../.kiro/specs/unified-language-support/verification/group-d.md#original-projects).
This addresses [R.1](../../../.kiro/specs/unified-language-support/qualification-amendment.md),
criteria 1.1–1.4, 2.1–2.5, 3.1–3.4 and 4.1.
[Research index](../README.md) · [Gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#original-scope)

## Hypothesis and falsification

Starting at the selected test call and following its constructor and
imports should recover the required source and test population on the
original inventory. An unresolved required edge, wrong owner, missing
file, inconsistent population or accepted adverse case refutes that
claim for the affected route. The previous qualification used broad
name expansion and separately supplied observation scopes.

## Frozen inputs and method

[Hashes](uls-original-scope/SHA256SUMS) · [Raw receipts](uls-original-scope/results.tar.xz)
· [Population audit](uls-original-scope/audit.json) · [Owner audit](uls-original-scope/owners.json)

Verified all six [archives](../2026-12-18/uls-inventory/dist/SHA256SUMS).
The full 869 inventory entries across the five snapshots matched their
recorded byte hashes after all temporary changes. The test locations,
answer key, manifest paths and project commands were supplied manually.
[The prototype](uls-original-scope/route.py) used the existing clean
Tree-sitter parser via [the native library](uls-original-scope/inspect.rs).
It selected the innermost matching call, traced construction and retained
local dependencies under bounded rules. It used syntax and constrained
text matches inside nodes. It did not execute imports or infer arbitrary
dispatch. The TypeScript rule follows local CommonJS requests under the
reviewed options and keeps the dependencies of the barrel.

The [suite](uls-original-scope/run.py) introduced a conditional alternative
on each real assignment in a disposable copy. It required two candidates
and a located gap, then restored the original bytes. These are syntax
challenges. The alternate constructor is not a second executed provider.
Each manifest changed in place at the same absolute root. All five
installed step plans rejected the stale snapshot before execution.
The positive planning check called the actual
[RunConfig reader](../../../native/src/adapters/driver/config.rs)
used by [step plan](../../../native/src/step/plan.rs). It compared the
selected input files and tests. No positive mutation run, complete
ordered plan, solver judgment, worker observation or publication is
claimed. The test commands in the configurations were not executed.

## Evidence and results

| Original route | Proposed production / test files | Observed result |
| --- | ---: | --- |
| Python · test_relative_seek → seekable.relative_seek | 3 / 1 | The export, implementation and recipes file measured together. The test reached the constructor at 3369. The helper evidence includes seek and consume. Earlier repair scope contained only more.py. |
| JavaScript · AVA → Queue.enqueue | 1 / 1 | Default import and constructor located. AVA was a declared external test dependency. The earlier repair added namesake.js. No runtime receiver claim. |
| TypeScript · queueTest → index → Queue.dequeue | 17 / 1 | The candidate retained PriorityQueue.dequeue and selected Queue. The installed measurement refused BSTree.ts importing ./BSTreeKV. The omission hit the same error. Neither established a scope check. Stopped before positive planning. |
| Java · testRemoveError1 → CircularFifoQueue.add | 2 / 5 | The two POMs agreed. The package and test hierarchy fit the original budget. Measurement and planning inputs matched, but the wrong remove entry invalidates helper evidence. |
| Rust · test_string → ArrayString.try_push_str | 7 / 1 | Re-export and six modules retained. Reported helper positions match the inherent implementation on this input. Feature and trait behavior remains unverified. |

The primary reports use “matched” for population agreement only.
The four measured rows matched their planning inputs. Python, Java and
Rust refused a removed production file by digest. JavaScript refused an
empty list at argument parsing. TypeScript's earlier ./util failure
and this ./BSTreeKV failure affect different imports under the same
extensionless convention. Do not select only Queue.ts to bypass that
dependency. The 17-file list is conservative, not proof that all files
affect the chosen operation.

The first [offline audit](uls-original-scope/audit.py) also compared
the two original repairs retained from checkpoint 361. Both source
implementations matched, but neither reviewed scope nor the protected
test bytes were identical to the upstream inputs. Protected tests are
expected to differ. They need a separately verified transition. No
review or attempt was copied forward. No corresponding complete
original ordered history was available here for the other three.

### Java helper correction

The primary witness table keyed methods by name. A later anonymous
class overwrote the outer remove. The [second audit](uls-original-scope/owners.py)
checked enclosing bodies without rerunning the paired controls. At
the call on line 243, the enclosing queue class starts its body at
53. The matching remove starts at annotation 317. The recorded one
at 393 is inside the iterator body starting at 371. Keep the wrong
location in the primary record. No correction to the candidate or
promotion of the Java result. The Rust audit also found competing
methods in arrayvec.rs. The observed correct locations in array_string.rs
do not establish order independence.

## Reproduction and limits

Use the repository's Rust 1.98.1 Bookworm container offline with four
CPUs and 6 GiB. Mount the checkout read-only at /repo, the frozen
engine directory at /core and empty local scratch at /trial. Copy the
six archives into /trial/projects/downloads. From /repo run the
[extraction script](../2026-12-18/uls-inventory/inventory.py) with
W=/trial/projects. Under sources, place java-src and java-test at
java/main and java/tests. The absolute root enters the snapshot.

The [build](uls-original-scope/build.sh) checks the exact local library
and engine hashes. Both are required to repeat the original experiment.
Run run.py with arguments py js ts java rs from /trial. Audit from
the repository root with audit.py and the evidence directory plus the
retained checkpoint 361 checks.tar.gz as arguments. Run owners.py
inside the container. These instructions describe the historical run.
The approved paired allowance was consumed once on each target.

The suite used 467 physical lines including the shared reader, scripts,
controls and both audits. The trial directory measured 27,328 KiB.
The 787,601 bytes of raw project results are included in a 52,344-byte
compressed archive with build and execution logs. No new dependency
or removed implementation. The fixture locations are manual and
specific to these inputs. Scope equality alone cannot qualify behavior.

## Consequence

Retire the standalone handoff between two different module resolvers.
A revised mechanism must share the same reviewed module and owner facts
across the native consumers and establish original test identity before
protection. The [combined decision](../../../.kiro/specs/unified-language-support/original-scope-decision.md)
keeps the existing targets and prior decision history. R.2, R.3 and the
4.3 repeat were not run. No acceptance criterion was relaxed.
