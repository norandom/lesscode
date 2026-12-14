# Different-code reduction through the ordinary step

Use the Rust stream monitor from 740311d and its original integration tests
in the SG22 extraction. Treat the library entry point, module and research
caller as a single measurable Rust scope. Replace the two maps of payload
vectors, key union and final per-sink concatenations with one sorted map
whose entries hold accumulated baseline and candidate text. Preserve event
order separately and cover candidate-only and empty-output sinks.

Run baseline and candidate through cargo-nextest and release-independent
native step plan, check, record and guard where accepted. Keep refusals.
Compare all 2,420 archived pairs and all 24,336 bounded commutative pairs,
full ordered public findings. Require a wrong candidate append direction
to change a public record. Declare and run a scoped SMT criterion for
per-sink text folding and presence through three events on each side.
Obtain a wrong-direction witness, then replay on the real compiled variants.
The model is supplied by the research criterion. Keep automatic extraction
and guard rejection distinct from tested behavior. Measure the complete
scope, count regression-test additions separately, and withhold adoption
if the installed workflow refuses the candidate.
