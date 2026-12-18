# H-ULS-336 · Compact invocation digest vectors

Frozen 2026-12-18 CET before execution. [C.3](../../../../.kiro/specs/unified-language-support/tasks.md)
needs a byte rule. Use R365's exact eight referenced values and
recorded hashes plus R406's observed ordered call states and loaded
pairs on both distributions, as distinct inputs. No field promotion
and no rerun of an exhausted ordinary publication trial.

Serialize selected subvalues as UTF-8 JSON, sorted by Unicode scalar
key sequence. Preserve strings without normalization. Escape quote,
backslash and U+0000 through U+001F as in serde_json compact encoding.
Use the five short control escapes and lowercase hex elsewhere.
No space outside strings, BOM or terminal newline. Preserve array
order. Allow null, booleans and signed 64-bit decimal integers without
leading zeros or negative zero. Reject floats, duplicates and invalid
UTF-8. Use lowercase SHA-256 of exactly these bytes. When verifying
a canonical vector require raw byte equality with its reserialization.
Do not require historical receipt envelopes to have canonical whitespace.

Compare independently implemented Python and locked Rust encoders.
Require the eight old digests, matching bytes and hashes on both
original distributions and Unicode/control/boundary vectors, changed
hash on reordered effects, and refusal of all invalid vectors.
Stop on disagreement. One isolated Cargo example build and two
verifications maximum, 300 seconds each in the R405 image, 1 GiB
additional space, 10 minutes total. One setup correction. Cap harness
at 160 lines. No change to ordinary readers, dependencies or status.
