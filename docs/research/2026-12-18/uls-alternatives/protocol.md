# R349 · Review competing TypeScript and Java declarations

H-ULS-267 · 2026-12-18 · One B-group decision for criteria
3.1–4, 4.1–2 and 4.4–6. Use the complete SHA-verified R347
TypeScript distribution and both Java source and test jars.
First run the same read-only native leads on the full files without
selecting a declaration. Preserve every candidate and gap. Then
use the requested class names Queue and CircularFifoQueue plus
module import or constructor evidence in the actual test to propose
one reviewed declaration. Keep the alternatives in the review.
Do not infer runtime dispatch or observed state from a name match.

For TypeScript, distinguish Queue from PriorityQueue, exported
source from emitted CommonJS and compiler options. For Java, match
the test's CircularFifoQueue constructor to the source class while
retaining all add overloads and the missing project build root.
Change the reviewed source and the actual test separately in
memory and require a changed snapshot. Omit the test jar and report
that the test lead is unavailable. A duplicate class or multiple
matching overloads must remain ambiguous.

At most two native leads commands and four controls, 45 seconds
each, 5 minutes total, one offline container with two CPUs and 2
GiB, 2 GiB scratch. No build, execution or new dependency. One
apparatus correction. Stop the affected claim on a false resolved
binding, missing alternatives, missing build context or a stale
review accepted as current. Retain all negatives, costs and omissions.

## Archive merge correction at 12:05 UTC

The first setup check found different overview.html bytes in the
source and test jars. No native command had run. Preserve both jar
hashes and the conflict. Combine only nonconflicting paths for the
read-only lead command and retain source overview.html in the merged
root. This consumes the apparatus correction allowance.
