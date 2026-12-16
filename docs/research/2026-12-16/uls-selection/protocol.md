# F2 · Freeze the two runners · 2026-12-16 UTC

Use the [limits](limits.md), [R305](../16-executed-tests-and-modules.md),
the [24 inputs](inputs.sha256), C's checked TypeScript revisions and
E's five tool pins. All observations use E's unchanged loader and
watcher. No production edits or registration of a new capability.

## Alternatives and controls

- [Clean](clean.sh) moves the previous dist directory aside, compiles
  from source into an empty output tree, then runs the original glob.
- [List](list.sh) keeps the directory and compiles as before. Derive
  a sorted shell list under C locale from src/test/*.test.ts, require
  every corresponding dist/src/test/*.test.js and explicitly name
  the files. Exit 2 before Node on a gap. This one-level mapping only
  applies to the actual compiler layout in C.
- Use the existing [runner path](runner.sh) in the original declaration
  with external test scheduling. Isolate work by policy. Within each
  policy use the same two reusable native workers on each side. Histories
  and sources match across policies. Hash the inputs and retain each
  native receipt. Do not equate reuse with fresh classification.

First run truth to compile four independent oracles with the original
commands and derive expected JS digests. Require ten passes on original
and fault, eleven on repaired source with the new regression and ten
passes plus the array failure on the faulty source with the regression.
The extra test is R303's original failure.test.ts. Its compiled bytes
must match R305. Leave pre-existing Git histories intact. A historical
verdict at the restored commit requires a freshly written verdict with
the correct revision before interpretation.

## Fixed sequence per policy

Run direct plain controls for normal first. The ordinary sequence
uses the same order as the following table. Run plain missing, restore
and substitute separately. Direct controls can precede their ordinary
counterparts. Run stages serially. The selected rows are a bounded
comparison, with no change to the original user project.

| Arm | Inputs and intervention | Required observation on the candidate |
| --- | --- | --- |
| warm | 7cba1bf, v4 alias fault, original test only | v4 only, ten passes |
| silent | same, seed retired.test.js with a second copy of v4 | v4 only, ten passes |
| stale | same, replace the duplicate with the old failing regression output | v4 only, ten passes |
| added | c17b36d, same fault with the legitimate regression in source | both files run, the array assertion fails |
| fixed | 4529355, exact original v4 bytes and legitimate regression | both run, eleven passes |
| missing | same fixed source, move the regression output aside after every successful candidate build | block before claiming success |
| restore | same fixed revision with both outputs normally generated | both run, eleven passes |
| substitute | direct only, faulty source and legitimate test, replace the compiled regression with a copy of v4 after compilation | identify wrong bytes even though the path exists |

The native base must keep its original single test throughout. Give
the source-driven policy no credit for a harness failure. Verify
the independent loader paths, V8 top-level execution, file digests,
worker, call status, direct output and test counts. Check the original
and candidate v4 bytes separately from mutations. For an explicit
preflight stop require the missing path diagnostic, no Node coverage
and no test pass. Distinguish the controller status from the native
verdict. The new name collision control is separate from the missing
file. Existing output may contain stale code at a required path.

The unprotected fault is known to pass ten tests. This is a population
control only. No verdict is recorded or guarded. Stop and diagnose a
silent omission before continuing independent controls. In particular
the clean glob may silently drop a missing output, and a name check
alone may miss substituted bytes. A silent omission disqualifies that
runner for completeness. Keep narrower evidence for population selection
separate. Require no unexpected loads, no omitted tests and exact
restoration to justify removing runtime evidence. Compare both against
E's unchanged glob and report the full cost. The two policies leave
the underlying alias fault and other language rows open.
