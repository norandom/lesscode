# B7 · A method name alone selected two declarations

The [12 frozen calls](variants.tar.xz) ran from 18:47:59 to 18:48:06
UTC on 2026-12-16. The same file declares a serializer protocol
method and the concrete Serializer.loads. Python discovery refused
all three inputs at the starting declaration with exit 3. It never
examined the requested call. This is a useful refusal under 3.2 and
leaves import selection untested. All nine other commands exited 0.

A fresh interpreter returned 7 on the signed input and reported a
missing separator on the bad input with either original or aliased
import. The profile shifted from line 330 to 331. The module-level
rebind changed both results to a signature mismatch. The stream still
advanced to 29 or 3 respectively. This is direct evidence of a changed
target outcome, independent of discovery.

Explicit import type and the original implicit type import produced
identical scope receipts, emitted JS trees and public stdout. Both
resolutions locate types.ts and rng.ts, but v4.js imports only the
runtime dependencies. Both stacks show rng.js. Scope names both rng
files. This is the same NodeNext subset as R300. Neither case admits
the package barrel or a JS pack.

## Dated follow-up freeze · 2026-12-16 UTC

The original 12 calls are exhausted. Preserve them unchanged. Test a
narrower question under the same deadline, storage, files and line
budget. Does choosing the concrete method retain import evidence while
recognizing the later rebind? Run three additional [line-selected
queries](seed.sh), 30 seconds each, no retries, no new project runs.
Use the reported lines 330, 331 and 332 confirmed against the source.
Require the correct owner, an import lead for the first two, and
uncertainty for the third. A retained import after rebinding requires
a separate warning about its validity. Even a useful suggestion cannot
discharge the dynamic provider obligation. No other expansion.
