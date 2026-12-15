# SG50 · Can the verifier reject the R282 query on its bytes?

Frozen 2026-12-15 11:43 UTC on 9cc5f63 before archive extraction,
build or lifecycle trials. Follow the [SG49 decision](../../../../.kiro/specs/solver-guided-reduction/research-loop.md#next-decision-after-sg49).
Use one serial Linux worker, 25 minutes, two harness repairs, 30 seconds
per lifecycle call and 900 seconds for build setup. No solver rerun,
production change, transfer, adoption or compression claim. Stop on
false acceptance or missing evidence needed to connect the repair.

Trust the R282 archive pinned by the published SHA-256, including its
separate attempt links, command evidence, selected plan, solver files
and native verdict captured by SG49 replay before guard. Establish the
expected inventory from these captures outside the submitted repository.
Check all three source and test trees, the 5447a31 reference, attempt
chain and executed commands. Never derive expected output bytes from a
challenged tree. Report what cannot be known from this archive.

Adapt SG44 and SG41 in scratch for the existing native verdict and
ledger and an external selection. Keep the existing evidence layout.
Check working outputs on the repair revision at record and actual Git
objects at guard. Allow the clean commit and its direct children for
the challenge, checking the complete tree against the repair. Require
a single append identical to R282, unchanged repeat on a later date
and clean c310f2c acceptance despite a different working query.

Challenge ed517e1 first, then 49b1c6b. Require the exact fault query to
fail for its bytes, including in a direct child of the repair. Also
omit query, omit and replace selection and answer, substitute the
prior attempt and supersede the active selection while leaving clean
evidence. Include changed command evidence, receipt, verdict and ledger.
Check both operations and ledger absence or byte preservation on refusal.
Distinguish trusted fixture inputs, verifier changes and installed behavior.
