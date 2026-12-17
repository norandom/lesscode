# R331 · Three of five original slices yielded one declaration and a test lead

**Keep the gate at revise.** A method name and a language found
useful leads in unfamiliar code. TypeScript had two declarations
and Java had no recognized test on the first pass. Five selected
suites missed a state fault. Each added public client exposed it.
The experiment supplied those clients. Automatic selection of a
method did not tell the checker which state must survive the call.

H-ULS-249 follows [R330](22-observer-references.md) for A.1–3,
B.1–3, C.1–3 and D.1–2 in the [bundle](../../../.kiro/specs/unified-language-support/remaining-work.md).
See [group 249](../../../.kiro/task_249_handover.md) and the
[gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#transfer-without-file-labels).
The [protocol](uls-unseen/protocol.md) was frozen at fffd9d04,
the [selector](uls-unseen/leads.rs) at 79ee8367 before inspecting
the project bodies. The compiler required borrowing the pack digest
at 4a137a0b. The [inputs and predictions](uls-unseen/inputs.md)
preceded execution at e715172f. The direct driver was recorded
at 4e8b64bf and the publication and boundary drivers at eac4be7e.

## Hypothesis and falsification

If the earlier roles can be inferred from syntax, one bounded
pass given a root, language and operation should find the declaration,
potential writes and a test lead across new components. A missed lead,
ambiguous choice, silent change of snapshot or unobserved call defeats
the associated claim. A passing suite is insufficient if an independent
client can distinguish the states. A selected fault accepted by the
protected workflow or changed behaviour after tracing stops that path.

The [replay kit](uls-unseen/README.md) uses an isolated export of
9130349 with the earlier grammar, reviewed inventory, observation and
local selection experiments. No production edit, new dependency,
solver run, random sample or use of the dirty worktree as an input.
The source archive separates unmodified selections, runnable slices
and oracles. These are deliberately selected operations and roots.
This tests transfer of the algorithm to new files. It cannot estimate
recall on a repository or on arbitrary programs.

## Selection and execution

| Project | First pass on unchanged files | Runnable selection and existing cases | Reference → fault |
| --- | --- | --- | --- |
| more-itertools | One relative_seek and one test file | 12 SeekableTest cases through pytest-xdist | After reading 10, a relative move of zero yields 20 → 30 |
| yocto-queue | One enqueue and one test file | Six AVA cases through a Node assertion adapter | Enqueue an empty string after 7. Size 2 → 1, head still 7 |
| typescript-collections | Both Queue and PriorityQueue declare dequeue | Restrict to Queue and imports. Six tests through Node with compiler output | Return 0 both times. Size and head (1, 7) → (2, 0) |
| Commons Collections | One add, many name matches, no legacy test lead | Port one circular queue test to Jupiter | Same null exception. Size and head (2, A) → (1, B) |
| arrayvec | One try_push_str, direct lead and an opaque macro | One test_string with std through nextest | Same rejected bc. Existing string length 1 → 0 |

All five runnable scopes produced the predicted paths. Static commands
ran with an absent PATH. A relocated test retained its lead. Deleting it
left no direct test. A copied declaration forced ambiguity without an
edit. A changed test invalidated the prior snapshot. Exact restoration
reproduced it. The TypeScript narrowing and Java test port were external
interventions. Preserve both original failures. Rust src/char.rs contains
tests and production code. The selector listed it under tests only.
The declaration used the union of both populations minus direct leads.
This recovers that file by construction and cannot generally identify
dual roles.

The selector returned four, five, five, eight and fifteen possible
effect sites respectively in table order. These include calls and
returns. They do not resolve receiver identity, aliasing, writes
through other methods or execution order. The entry marker showed
a call during the suite in each of 20 comparisons across original,
trailing newline, fault and exact repair. Plain and marked results
agreed on all 20 added client runs. No evidence here binds every
use to its target or establishes safety of arbitrary inserted names.
Keep the [helper checks](22-observer-references.md) separately.
The original Python command omitted the offline package path.
Recovery reused the completed scan and exposed the pinned packages
at ba46c0f4. No completed comparison was rerun.

## Real boundary

The separate uuid control used v3 with a URL namespace on the known
project. The manifest selected the JS launcher and its relative import
identified the emitted handler. The trial assumes the source layout
and tsconfig output convention. The JS scan located the import but
no v3 declaration. The native TS scan stopped at index.ts line 1,
column 7 on the type export. All four compiler builds succeeded.
Each passed 19 isolated tests and the direct handler check.

A loader hook logged request arguments and digests for every file
module. The bytes supplied by the loader matched disk. The original
request for example.com yielded a0473a67-27a1-3c05-a2d1-5c134639347f.
Prefixing the name with ! at the launcher changed the reply to
35ae3447-2775-3399-bb8f-d81a13fe679d. Removing that prefix in the
handler restored the first reply while the loaded handler still
received !example.com. Both plain and traced outputs matched the
Python uuid3 expectations. The repaired manifest matched the original.
Whitespace in the namespace raised an invalid UUID error. Removing
the handler prevented execution. These traces establish the handoff
at load time. They leave general source mapping and joint publication
open.

## Native refusal and repair

Each disposable main branch committed the original state from a
successful client, the declaration, the extra regression and the
fault separately. The experiment used the selector's file lists
and an explicit method focus. No marked file entered a publication.
The native check refused all five protected faults during testing.
The worker logs show each predicted state. The earlier unprotected
runs were direct tests. There was no unprotected native acceptance
experiment here.

Each repair restored the exact source while retaining the extra test.
All five local checks selected a fresh result after the prior refusal.
Each recorded one entry, passed guard, then rejected both record and
guard after a new source commit. The observed value comes from a
trusted, separately executed client using a trial criterion. The
provisional receipt has no discovery plan digest. Matching Git blobs
and pack hashes during audit cannot turn it into a proof of loaded
inputs, a complete worker identity or an independent state model.

| Repair check | Selected sites | Sites without an operator | Mutants killed / survived before → after regression | Logged calls | Summed seconds |
| --- | ---: | ---: | --- | ---: | ---: |
| Python | 6 | 2 | 4 / 1 → 4 / 1 | 34 | 141.501 |
| JavaScript | 7 | 1 | 5 / 1 → 5 / 1 | 45 | 9.771 |
| TypeScript | 7 | 4 | 3 / 0 → 3 / 0 | 62 | 101.829 |
| Java | 16 | 3 | 10 / 4 → 12 / 2 | 49 | 117.507 |
| Rust | 20 | 17 | 4 / 0 → 4 / 0 | 33 | 106.313 |

Sites can have multiple mutations. The Java test newly caught
swapping the null check with the next statement and dropping the
throw. It still missed the empty exception message and changed return
value. Preserve the JS and Python survivors and the Rust operator
gaps. No SG56 claim follows from these focused runs.

## Cost, reproducibility and disposition

Written 2026-12-17 at 21:49 UTC. The first compilation started at
21:33:58 UTC and the corrected dev build finished at 21:35:26.
[Focused nextest](uls-unseen/nextest.txt) passed 17 with 232 skipped.
The live checks ran 21:37:29–21:47:56 UTC. Two matching [audits](uls-unseen/audit.txt)
finished by 21:48:06. All 223 commands fit the frozen limits. The
[records](uls-unseen/records.tar.xz) include stdout, stderr, timing,
the first Python error, Git bundles, mutation receipts and boundary
traces. The [input archive](uls-unseen/inputs.tar.xz) retains upstream
notices and both populations. The [uuid 11.0.5 sources](../2026-12-16/uls-d/inputs.tar.xz)
are reused from [R304](../2026-12-16/15-real-command-boundary.md).

The new selector is 126 physical lines plus the reused CLI wiring.
New scripts, including extraction, audits and orchestration, total
581 lines. Fixture populations measured with wc contain 22,344
original, 18,546 runnable and 43 oracle newlines including metadata
and licences. They overlap. The dev tool is 38,572,272 bytes, up
189,344 bytes (0.49%) from R320 and 140,952 bytes from R324.
This includes the observation and selection patches. The experiment
adds machinery and removes no shipped code. Neither a whole-system
saving nor platform qualification has been demonstrated.

Keep the selector as a source of leads only. Additional syntax rules
can address the two initial misses but cannot establish which state
matters after a successful call or a rejection. A supplied observation
per operation would keep the central manual step. The [design decision](../../../.kiro/specs/unified-language-support/remaining-work.md#probe-generation-decision)
is whether to evaluate deriving observations from existing client
usage and tests, with these independent clients held back as oracles.
Preserve incomplete evidence and all prior counterexamples.
