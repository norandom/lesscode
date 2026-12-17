# R322 · Which test actually depends on a candidate?

H-ULS-240 for [B and C.1](../../../../.kiro/specs/unified-language-support/remaining-work.md#b--language-evidence).
In each reviewed [R303 slice](../../2026-12-16/uls-c/README.md),
does changing just the declaration selected by [R300](../../2026-12-16/uls-b/effects.md)
affect the observer, suite and isolated regression, with no such
effect for the alternative? Any disagreement defeats automatic transfer
of a test lead. Especially challenge the two v4 cases with supplied bytes.

Use the same licensed inputs, compiler modes, providers and observers.
Use the locally available cargo-nextest 0.9.152 in place of 0.9.143.
Create five clean copies per language. Compare original, selected
declaration raising a distinctive error, namesake raising it, R303
state fault alone and restored original. Compare encoding.want_bytes
to the observer namesake, Node rng to browser rng independently in
JS and TS, ExtendedBufferedReader.read() to its array overload, Mode
to Other on length_bits_count. Python and Rust alternatives belong
only to the observer. Mark exclusion from tests explicitly.

Run the suite without the regression, the regression alone and the
observer separately. Keep the order and clean build output per arm.
Require a real diagnostic on perturbation, never infer an executed
call from success. Require equal original and restored observations
and passing tests. Check fault with the original error and changed
state, passing existing tests and failing regression. Preserve all five
divergent provider controls from R300 as unresolved. Report selected
tests and limits. No mutation score, native verdict or solver claim.

Use the offline two-core 2 GiB runner. Allow 20 minutes from freeze,
3 GiB scratch, 100 calls including builds at 45 seconds each, 540
cumulative command seconds, one diagnosed setup correction per
language, no retry of outcomes. Stop an affected arm on setup failure,
an unrecognized failure or a timeout. Keep independent controls.
Allow two offline audits. Target at most 230 new executable lines
including setup and audit. No added dependency or runtime hook.
