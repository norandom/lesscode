# B6 · What survived the comparison

The [native calls](consumer.tar.xz) produced 56 answers. The repeated
output matched byte for byte. The [audit](audit.py) checks each against
the corresponding frozen array, stream bytes, binding, identity and gap.
A 1 in [the matrix](matrix.tsv) indicates a difference in that column.
A row of zeros carries no completeness claim.

| Input | Rows | JSON event differences | Stream differences | Separate metadata differences |
| --- | ---: | ---: | ---: | --- |
| Original, blank line and restored | 15 | 0 | 0 | None |
| Omitted writes | 6 | 6 | 6 | None |
| Additional provider execution | 5 | 5 | 5 | None |
| Reversed last two lines or missing tail | 10 | 10 | 10 | None |
| Two events joined with identical bytes | 5 | 5 | 0 | None |
| Equal-output arm substitution | 5 | 0 | 0 | Run identity in all five |
| Changed definition or missing provider | 10 | 0 | 0 | Binding or gap in all ten |

The ordered array comparison is reusable for a supplied sequence.
The stream monitor correctly preserved its byte contract. Joining
events invalidates its use as a sole event comparator. No semantic
approval was made by either function. The first JSON difference
was often earlier than the error. Python exposed the valid cursor
at index 2, both uuid cases the direct output at 0 and the Java
line edit the valid line at 6. The Java position and Rust cases
reached the relevant post-error read first. Reporting one difference
cannot establish that every pre-error write was observed.

The declaration parser accepted all plain controls, including JS
syntax in the language field. No pack lookup was requested. Adding
bindings failed as an unknown field. The narrower trial-counts-v1
decoder rejected each supplied record. CoverageGap round trips retained
location and reason and dropped providers and consequence. This explains
why an equal sample with the same unresolved gap has no difference
but cannot justify a complete verdict.

The swap uses the independently named restored run. Its source manifest
strings include the arm path, even when file contents match. Identity
comparison detects the change of run. Expected identity for ordinary
rows comes from the same frozen archive. Synthetic event and metadata
changes isolate comparison fields and retain the original identifiers.
This experiment does not authenticate a result, validate an arbitrary
source binding or infer providers from execution.
