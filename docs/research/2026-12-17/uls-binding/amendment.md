# A fourth definition · 2026-12-17 13:16 UTC

The original ran once. [The evaluator stopped](live.txt) after
the native comparison. It expected three definitions but the
serializer suite itself defines BadUnsign.unsign at line 103 inside
test_loads_unsafe. It assigns that class to the serializer at line
110. The frozen adapter kept the definition. It would be wrong to
remove this name match or call it reachable from test_file on this
evidence. Retain all four and keep reachability open.

Apply [the correction](review.patch) only to the evaluator in
scratch. Require exactly four, including that file and line, in every
row and in the single sample. Reuse the original outputs untouched,
run its outstanding challenges and the other six arms once. No
changes to the sources, collector, consumer, budget or gate. Count
the first interval from creation to final write of live.txt
(13:16:04.095622048 to 13:16:07.957148822 UTC) less the pytest
subprocess as a conservative upper bound including container startup.

## Replay link · 2026-12-17 13:21 UTC

Corrected the relative link to Group A after validation and refreshed
the replay checksums. The original protocol and hash list remain at
fc31e06. No experimental setting, prediction or executable changed
in this link correction.
