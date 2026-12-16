# SG59 · Can changing integer returns expose a missing assertion?

Preregistered on 2026-12-16 after [R292](../03-terminal-colour-faults.md)
under the [source mutation criteria](../../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means).
Review inline. This is a feasibility test on independent code selected
after inspecting source and tests. No blinded score, input generation
comparison, solver, production or release decision. Exclude both
previous terminal colour examples.

## Freeze

Use keyboard-types 0.8.3 from the local Cargo cache under MIT.
Archive SHA-256 `0fbe853b403ae61a04233030ae8a79d94975281ed9770a1f9e246732b534b28d`.
The public Rust method Key::legacy_keycode returns a number for a
logical key. Compare the published behaviour, including both defaults.
Use the archive's lock, Linux x64, all features, offline Rust 1.98.1,
nextest 0.9.143 and separate doctests. Keep the SG58 core by digest.
Freeze all eleven modules in one ordinary plan focused on this method
and first_char. Use no annotations or outcome reuse. Keep the same
source, tests and flags throughout the original-suite comparison.

Compare native planning with a disposable rule that increments each
standalone unsigned decimal match result by one, one site at a time,
in source order inside the reviewed method. Match only a complete
result between the arrow and trailing comma. Include nested arms and
both defaults. No hand-picked replacements or feedback. Require all
31 sites. The text rule is local to this reviewed layout.

## Decision and stops

- Require at least one previously ungenerated source change that passes
  the original suite, changes an observed public value and fails a new
  test replaying that input. Require the clean implementation to pass
  with the test. Report all candidates, duplicates, invalid builds,
  detections, unchanged observations and distinct affected cases.
  Do not credit a fault solely for surviving the suite.
- Freeze a public observer before running mutants. Check all named keys
  and all 128 ASCII characters, empty, two ASCII characters and a
  multibyte character. Repeat the clean source and compare raw outputs.
  Use the first differing input per survivor to create one shared test
  of baseline behaviour. Replay every confirmed difference against it.
- Separately run an equivalent integer spelling and an out-of-range
  integer in the first arm. Expect no observation change and a compile
  error respectively. No scoring credit. Reject stale builds or missing
  tests. Stop on unstable controls, unexplained failures or timeouts.
- One ordinary plan, up to 31 changes per rule, 20 minutes from first
  plan, 600 seconds for planning, 120 per build or test command and
  4 GiB scratch. Keep attribution serial. No claims beyond this method
  and configuration. No changes to the upstream crate.
