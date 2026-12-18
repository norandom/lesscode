# R344 · Exact archived Java mutations

**Revise.** Both direct probes now use byte-identical source for the
archived timeout mutations. Each reported an unexpected
ArrayIndexOutOfBoundsException before the queue read. The original
source matched all four reference outcomes, including the state
check after the expected null error. The prior write followed by
that error also produced the expected state.

H-ULS-262 · [Frozen protocol](uls-outcome/exact-protocol.md) at the
preceding commit. Written and executed 2026-12-18 UTC.

## Correction and evidence

The R343 probe read and wrote the Java source as text. Python
normalized its CRLF line endings. On 2026-12-18 at 10:55 UTC,
inspection of the archived bytes found 433 CRLF endings. Replacing
only the recorded tokens without changing other bytes reproduced
mutation 10's SHA-256 `5ac9f991be3c1ad18fb1b9cca420222c97208ac69fc17c2ae7fa8ccaa856e404`
and mutation 11's SHA-256
`5b10702c74655693aa8b020e129be2e5038158a8234c57fec89c56737b2e157c`.
The earlier interpretation that these were different mutations is
withdrawn. Its raw outputs remain preserved as an apparatus result.

The [exact probe](uls-exact/probe.py) checked each hash before
compiling. The [run log](uls-exact/probe.txt) records the first two
completed cases and the initial reset hash check failure. A single
apparatus correction targeted the reset inside `add`. The completed
[reset result](uls-exact/reset.json) is retained. Three successful
compilations and runs each took about one second in the pinned
container. The original deadline of 15 seconds remained unchanged.

## Claim and remaining checks

The direct probe confirms a public outcome difference before the
state read for the exact archived source mutations. It does not
change either archived timeout classification. The native generator,
observer, plan and active review are still bound to their previous
bytes and comparison order. A native check must demonstrate that
an early confirmed difference is retained while an expected error
still requires state, then test a no-difference stall, publication,
the crossing and earlier reader outcomes. Without those checks,
acceptance remains withheld under 6.3. No installed qualification.
