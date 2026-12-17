# Audit setup correction · 2026-12-17 19:06 UTC

The first audit stopped at line 53 with `KeyError: '.'` after
confirming the legacy and repeat streams. The reader split
`item["file"].split("/", 1)` at the leading dot from a relative
measurement root. For example, emitted_measure-scope reported
`./arms/base/dist/esm/bin/uuid` and the manifest begins at arms.
Strip only the literal leading `./` for the manifest lookup.
Preserve the exact emitted paths and require the same digest, status,
output, gap and classification checks. No change to the executable,
inputs or recorded calls. One setup correction before the completed
live-output audit and archive audit. No CLI repeats.
