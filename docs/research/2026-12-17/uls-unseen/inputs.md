# Held-out inputs and predicted faults

Frozen after selector 79ee8367 and before live comparisons. Neither
the five operation names nor the following paths are in the selector.
The [protocol](protocol.md) governs this trial. Preserve upstream test
sources separately. The test adaptations use existing runners. The
first structural pass uses the untouched tests. Evaluate the executable
slice separately where it differs. Use an extra public client as the
independent oracle. Do not feed its assertions to discovery.

| Source and selection | Controls and prediction |
| --- | --- |
| more-itertools 10.5.0, MIT, seekable.relative_seek | Consume 10 from 10,20,30. A zero relative move leaves 20 next. Treating zero as one gives 30. Run upstream SeekableTest via pytest-xdist. The prior prepend choice would compete with recipes.prepend. |
| yocto-queue 1.1.1, MIT, enqueue | Queue an empty string after 7. Dropping it leaves size 1 instead of 2. Use all AVA assertions through Node test assertions. Compare tag and package implementation. |
| typescript-collections Git 309bb1b6955b403b212309531607b8d17df152e5, MIT, dequeue | Remove 0 from 0,7. Skipping removal on zero leaves the same return but size 2 and head 0 instead of 1 and 7. Test the Queue import closure separately from the wider PriorityQueue ambiguity. Use upstream assertions through node:test. |
| Commons Collections 4.4, Apache-2.0, CircularFifoQueue.add | Fill a two-place queue and add null. Removing the oldest item before throwing leaves only B instead of A,B. Preserve NullPointerException. Exercise the upstream circular test via JUnit Jupiter. Preserve the legacy test detection result separately. |
| arrayvec 0.7.6, MIT or Apache-2.0, ArrayString.try_push_str | Start with a in a capacity-two string. On rejecting bc the existing a must remain. Clear it on the rejection arm. Use the std build and upstream test_string via nextest. No optional features, benches or serde tests. |

Check the new cases with only the language, root and method name.
Use the same frozen placement for the same source. Test a moved
client, a copied declaration, no test, a changed test and exact
restoration. Run the independent oracle on a plain copy and on
an instrumented copy. Require an actual entry event on supported
paths. Compare upstream results without the new oracle first. No
claim of a missed fault if an existing test fails.

Exercise the real uuid JS launcher and TS v3 handler as an independent
control. Use Python uuid3 on a URL namespace and a changed name.
A JS prefix should change the request and a compensating TS edit
should restore the UUID. Require build, direct handler, upstream
suite, integrated output and missing handler checks.

## Provenance

The [archive hashes](dist.sha256) include both JS and TS distributions
and Git archives. JS tag v1.1.1 matches the npm source. The npm
typescript-collections 1.3.3 archive lacks authored TS. Its registry
gitHead selects a commit whose package.json still says 1.3.2. Report
the commit as the source identity. The guessed TS tag and first
Python archive route returned 404. The PyPI release metadata supplied
the source archive and SHA-256. Use Maven Central source and test
source jars and the cached Cargo registry crate. Retain the component
manifests, licence files and exact selected sources. No project
dependency is installed in Lesscode.
