# Integration diagnosis · 2026-12-16 at 19:41 UTC

Stop inferring preservation from the separate checks. The base and
awaited-import control agreed on all four traces. With the trim,
both space-sensitive inputs changed at receipt, despite identical
starting arguments and receiver digest. The user-supplied spaces
in the name were discarded. The malformed namespace became the
recognized DNS alias, replacing the TypeError and exit 1 with a UUID
and exit 0. The independent handler still rejected the malformed
namespace. The launcher stub sampled only nominal inputs and all 19
upstream tests exercised library code. Neither checked this handoff
on a space-sensitive input.

Keep this as a counterexample to those checks. A stronger standalone
launcher test could detect this edit. Proceed only to the scheduled
repair, missing endpoint, native controls and archive review.
