# H-ULS-356 · Independent review authority

Frozen 2026-12-19 CET. [C entry](../../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates),
6.1, 6.3, 8.2 and 8.3. Revalidate the [approved change](../../../../.kiro/specs/unified-language-support/production-review-authority.md)
from [R424](../09-artifact-identity.md). A separate operator-selected
commit must prevent the declaration from replacing its own reviewer.
Keep the native attempt writer and reader semantics fixed.

Apply the authority check to the R424 source delta on e3f5593c in an
isolated Linux copy. Use both MIT project histories archived with R424.
Require each original plan to succeed under its exact operator pin.
Check that an absent pin, shorthand ref, wrong revision, changed or
removed policy and a substituted base with matching new observer and
projection cannot enable the old plan. Exercise check, record and
committed guard refusals and require no ledger append. Test a pin
against omitted policy and declaration on both candidate and evidence.
An adverse test must reach the relevant refusal, not merely exit.
Check the unpinned legacy guard and source budgets. No new project
execution or installed qualification is claimed. Fresh execution and
both readers still require combined C verification.

Allow 30 minutes from staging, three compile cycles and two harness
corrections, 80 CLI commands per history, up to 6 GiB isolated output,
2 MiB committed archives, six CPUs and 7 GiB container memory.
Limit the authority change to 350 added lines including callers and
test scripts. Stop the affected claim on a lost positive control,
wrong reason, accepted adverse case or budget breach. Preserve every
failure. Proceed only for the proven selection boundary.
