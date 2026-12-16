# SG62 · Can one alphabet test replace seven QR examples?

Preregistered on 2026-12-16 after [R295](../06-mixed-qr-mutations.md)
under the [source mutation criteria](../../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means).
Review inline. Use the same inspected qrcode 0.14.1 source, Cargo.lock,
default features, offline Linux x64 toolchain, Rust pack, public caller
and panel as SG61. Verify the archive and replay its audit before use.
No blinded claim, upstream edit, production approval or solver trial.

## Freeze the changes before implementing the candidate

Take all 24 distinct SG61 files as previous checks. Include every file
once. Generate 45 new changes independently of earlier test outcomes.
Sort all 45 documented bytes by SHA-256 of ASCII SG62 followed by the
byte. Exchange the mapping of each byte with the next, wrapping around.
Use a local substitution before the original digit match. Every byte
participates twice. Freeze all choices by digest before writing the new
test. No replacements, filtering by outcome or extra scored inputs.

Repeat the clean suite before and after the changes. An identity mapping
must agree with clean results. Replay the wrong hyphen as a positive
control. As a limit check, make only the full segment `00` encode as
`01`. Require a public difference on that pair and record detection by
each suite. Keep controls outside the score.

## Comparison

Add separate Rust integration test binaries to the disposable copy.
Keep the seven archived examples unchanged. The candidate must check
all 45 single characters through the public operation on normal version
1, comparing success, length and all bytes with expectations calculated
from alphabet order. Include a compact control that checks the same
seven constants in a loop to expose savings from removing test setup.
Freeze all test files and the runner before evaluating changed source.

Run the original 106 nextest cases and all three additions together
without early exit, plus the original doctests and independent caller
for each file. Require unchanged previous nextest, doctest and caller
outcomes. Compare the compact control with the seven examples on every
file. Check the fresh public results against an independent exchange
of symbols in the SG61 input panel. Ignore the same 211 unsupported
bytes for scoring. Preserve build errors and missing evidence separately.
Stop on disagreement, missing runs, control failure or timeout.

Count a fresh detection only for a distinct sequence of scored outputs
that differs from clean and passes all original tests. Compare added
suites by failing tests on those changes. Report existing detections
separately. Require no lost detections on previous or fresh files and
at least one new detection over the examples. Measure complete test
files by bytes, physical lines and syntax tree leaves. Require fewer
bytes and leaves than the archived suite. Report native density verdicts
and the compact control separately. These small tests cannot clear the
400-leaf absolute reduction threshold. This is a research comparison.

Allow 25 minutes for serial trials after selection, 4 GiB scratch and
120 seconds per command. Use cargo-nextest and cargo test --doc.
Do not optimize elapsed time or infer equal assertion counts from
equal numbers of source changes.
