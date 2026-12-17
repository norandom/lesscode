# R327 · Can the static review supply the observed probe sites?

H-ULS-245 for [A.3, B.1 and C.1](../../../../.kiro/specs/unified-language-support/remaining-work.md#bundle-disposition).
Before choosing a dependency, check whether R324's archived native
review alone names the test entry, operation, provider and effect
locations used for R325. Can we remove the dependence on TypeScript
in the JS-only project by consuming those existing spans directly?

Use the same licensed slices, frozen native sites, R322 sources and
R325 edits. No new build, runtime probe or parser. Compare original
source and regression digests with R325. Check test call leads
(load, v4, nextToken, push_alphanumeric_data), operation and candidate
declarations and exact write sites. For JS check whether every
insertion into the test, v4 and rng coincides with a recorded
boundary in that file. Check TS emission separately. Count only
identical bytes for direct position reuse. A hit is necessary for
direct copying, insufficient for a safe insertion. One missing site
or changed artifact defeats direct reuse. Keep ambiguous declarations
and dynamic effects unverified. Check the JS project's tool manifest.

Two offline inspections within ten minutes, 256 MiB scratch,
2 GiB and two CPUs under the same Linux image, 30 seconds each.
One setup correction. Maximum 95 executable lines. Stop affected
claims on missing input or disagreement. No changes after inspection.
Record remaining manual mappings separately. No production change.
