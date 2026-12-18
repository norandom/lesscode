# Group 319 · Release-readiness bundle reconciliation · 2026-12-18

The [remaining-work bundle](specs/unified-language-support/remaining-work.md)
now reflects groups 308–318. The R393 original-distribution selected
test has SHA-256 `25ff3da26039fa99b2b859f35b5105fd378b58d6289c56d8afb90fc5f63e4a3b`; the R365/R397 adapted reviewed test has
`b71aaccd8a4992d8b1d7a39c1d8b88377148747f99567c68dcce0ea40adbd216`.
Their attempt IDs and check surfaces also differ. This is a static
identity comparison, not a new experiment or a failed ordinary reader
run. A disposable clone used for the inspection was removed after path,
owner, mount and container checks. The revision is documented in the
bundle; earlier research records are unchanged.

The next eligible C-group feasibility integration needs a fresh review
of the original test, a current native and worker attempt in one scope,
and ordinary check evidence with open obligations. Challenge stale
source, absent effects, mixed attempts and false completeness through
ordinary readers, then test a protected repair. A and B work on the
other languages remains independently eligible. None of the five
installed paths meets the release minimum. The prototype gate remains
revise, design unapproved and production tasks absent. No product edit
or push. Inline review checked source/test digests, phase flags and
bundle dependencies. Kiro CLI status/check found zero errors and
warnings; tasks missing is expected.

Home had about 232 GiB free, the disposable lesscode cache was
1,616,948 KiB, and shared `native/target` was 11,485,932 KiB at the
last measured group. No build was started for this reconciliation.

## Amendment · 2026-12-18

The statement above that a fresh original-distribution attempt is
required overstates the evidence. R365 already has a working adapted
Python check → record → guard integration; R393 already captured an
original-distribution paired attempt. The mismatched test and attempt
identities bar directly splicing R393 and R397 records, but do not by
themselves prove that R393 must be rerun. First test whether the
retained R393 artifacts can be bound to an exact review and consumed
by the ordinary reader using the existing Python path. Recapture only
if that check identifies a concrete missing or stale input.
