# Decision study · 2026-12-16 UTC

[The question left by R301](../12-native-observation-consumers.md)
concerns two obligations. A sampled execution cannot rule out an
unresolved provider. A changed read after the same error on a fixed
input still disproves preservation for that input. Require both results
to survive together. Withhold an observation if its own run is invalid.

## Baseline and falsification

At 399695f81f80212d8503c4847762556396fbc509, step/verdict.rs:97–134
records individual checks. not_judged sets the overall result even
after a refusal. step/reviewed_check.rs:107–141 restores a refusal
when a concrete difference is available. Compare these two existing
paths in [an example](decision.rs). Reject a candidate combiner if
a required gap disappears, equal samples earn acceptance, an invalid
run supplies a difference or an independently confirmed difference
fails to refuse. Stop expansion on a false acceptance.

Use the actual private finish function in a [disposable export](prepare.sh)
with two visibility changes only. Supply an error for an unavailable
obligation and use its first-difference field when warranted. This
exercises precedence inside the solver-specific combiner. It does
not execute a solver or establish dispatch support. Use a minimal
in-memory Context only to initialize Verdict. Do not write a verdict
to a product tree. No ordinary step or approval follows.

## Freeze

Setup began 18:52:29, deadline 19:22:29. Use [R300](../uls-b/protocol.md)
for revisions, licences, test leads and exact Linux x64 build inputs
and [R301](../uls-b2/protocol.md) for the reviewed sites and output
expectations. No new dependencies. The [controller inputs](freeze)
and [build list](build.sha256) bind the example, lockfile, schedule,
provider list, prior requests and R300 manifest. Verify the 717 R300
input hashes before and after the [fresh runs](launch.sh). At most
100 project paths per language before copies, 2 GiB scratch, one
600 s offline locked build, 21 project commands at 45 s each, two
identical passes of 140 decisions at 30 s per pass. One setup correction
per stage with logs. No outcome retries. No project suites or search.

One shared decision must replace five ad hoc precedence rules without
new language conditions in the combiner. Cap the spike at 310 physical
lines for controller, launch, native example and audit together. Report
previous observers and retained case data separately. Count reductions
only if previous work actually disappears.

## Observations and controls

For each language compare the fresh original with a blank-line edit,
an equal-source restore and each omitted write. Exercise a single
provider under the [schedule](schedule). Preserve R300's alternate
provider outcomes as prior evidence. The open question concerns an
unobserved choice. The fixed observation below concerns a specific
invocation. A counterexample on that invocation does not require the
same effect on every provider.

| Target | Fixed read in plain stdout, one-based | Separate choice still open |
| --- | --- | --- |
| Python | 6, cursor after missing separator with Signer | Other signers can change the result |
| TypeScript | 7, aliased bytes after range error | Supplied bytes bypass the optional generator |
| JavaScript | 7, aliased bytes after frozen output failure | Same separation on independent ESM input |
| Java | 4, lexer position on strict EOF or 10, public line on the separate line edit | An alternate reader can change parsing |
| Rust | 6, bit state with alphanumeric writer | Dispatch to byte mode changes the error |

[Controller](messages.py) compares actual files against normalized
R300 arm manifests, including every path and digest. Compare the host
run ID against the schedule, stdout against the prior pinned hash and
actual bytes against the receipt. Require zero exit. Check both arms
before selecting the specified read and preceding error. Compare the
supplied gap to the independently pinned site list with exact order.
Always carry the expected open obligation. Damaged gap metadata must
be marked invalid. It must not erase a separately validated read.

- Sixteen comparisons each have five forms. Use intact evidence, drop
  the final provider, remove the consequence, remove the site or omit
  the whole gap. Expect 50 open equal samples and 30 composite refusals,
  including 24 with damaged metadata. Expect the simpler aggregate
  to retain the check but report not judged even on a difference.
- Five equal-output restores replace the blank-line arm. Five restores
  replace the baseline with identical source and output. Separately
  alter run, source, output digest, status or body for one equal and
  one unequal pair in each language. All 60 controls must withhold
  the concrete claim. A stale refusal counts as a failure too.
- Require the same decisions on exact replay. The controller and
  archives are trusted fixtures. This tests accidental substitution
  and decision semantics within their boundary.
