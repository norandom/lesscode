# SG63 · Can a compact QR test cover both positions in a pair?

Preregistered on 2026-12-16 after [R296](../07-qr-alphabet-test.md)
under the [source mutation criteria](../../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means).
Use the same inspected qrcode 0.14.1 source, packaged lock, defaults,
offline Linux x64 tools, public observer and panel. Verify both earlier
archives before evaluating the candidate. Research only, inline review.

## Independent selection

Replay all 24 SG61 edits and all 45 SG62 exchanges. Keep the SG62
identity, wrong hyphen and `00` controls separate. Add a single-only
control that substitutes `1` for `0` only on a full input of `0` and
a longer-input control that changes `12AB` to `12AC` only. Verify each
public difference. Neither control earns credit.

Sort the 45 symbols by SHA-256 of ASCII SG63 followed by the raw byte.
Map each of the first 12 to the corresponding byte in the next 12.
For each mapping, change the first position of a complete pair and
then the second in a separate file. Apply the rule to every full pair
in a segment. Preserve any unpaired tail. Each of the 24 fresh edits
must affect exactly 45 of the 2,025 ordered pairs and none of the 45
singletons. Check the full scored outputs with an independent input
substitution and the archived bit-string calculation. Freeze changed
source digests before writing tests. No outcome-based selection.

## Decision and budgets

Use one self-contained Rust integration file, with distinct single
and pair checks for normal version 1. Compare success, length and
bytes. Cover all singletons and ordered pairs, allowing at most 2,070
public calls per clean candidate run. Require fewer than 1,090 bytes
and fewer than 349 syntax tree leaves for the complete file, the
original SG61 test cost. Report physical lines, the native verdict
and the added cost over the SG62 alphabet test separately. Keep the
native 400-leaf absolute reduction requirement unchanged.

Require clean passes before and after, agreement on the earlier
outcomes, no lost earlier detections and detection of each fresh swap
of one character value that escapes the original suite. Require at
least one additional distinct finding per position beyond SG62.
Score each distinct changed sequence of 2,221 public observations once
per position only if the existing crate tests and doctests pass and
the candidate fails. Keep the 211 unsupported bytes outside the score.
Report the pair check alone. Require detection of the known `00` change
and the single-only control by the combined test. Report the longer
control separately as a scope challenge.

Allow 25 minutes from selection, 4 GiB scratch, 120 seconds per
command per file, 100 original or changed builds including controls
and clean repeats after setup. Run serially. Include the same 115
nextest cases as SG62 without early exit, both candidate checks,
doctests and the unchanged observer for every file. Freeze tests and
runner before trials. Stop on timeout, unstable controls, unbuildable
files, unexplained disagreement or missing evidence. Report unknown
outcomes separately. Never replace a failed case.
