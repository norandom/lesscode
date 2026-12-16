# R304 · A JavaScript launcher changed what a TypeScript command received

**The separate checks missed two changes in the real uuid command.**
Trimming the name produced a different UUID. Trimming an invalid
namespace replaced an error with success. Both changes were visible
in the arguments received by the handler. Keep an independent check
of the invocation. The ordinary driver could neither select the
launcher nor connect this call. The [feasibility gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#transfer-and-integration--2026-12-16)
remains **revise** for all five targets.

- Written 2026-12-16 at 19:44 UTC. Setup began at 19:37 UTC.
  The logged executions ran from 19:40:27 to 19:41:41 UTC. The
  offline checks ran at 19:42–19:43 UTC on the same day.
- H-ULS-D follows [R303](14-ordinary-checked-steps.md). Completed
  the bounded [limits](uls-d/limits.md) and [protocol](uls-d/protocol.md)
  fixed at 004ba39 and b422efe. The initial limits preceded inspection
  of the launcher body. The second freeze preceded execution.
- [Requirements 7–9](../../../.kiro/specs/unified-language-support/requirements.md)
  govern this study. Requirements alone have approval. The
  [review across five languages](../../../.kiro/specs/unified-language-support/alignment.md#review-after-the-four-feasibility-groups)
  separates new results from historical controls.

## Question and disproof

Can separate checks of the launcher and the receiver establish that
the command still implements the user's request? Reject that inference
if both sides pass but the real command changes on the same arguments.
Withhold the comparison if tracing changes the result, an endpoint is
missing or the builds differ outside the declared edit. To justify
replacing the external assertion, require ordinary Lesscode evidence
of the handoff and a reproducible refusal.

## Frozen inputs and execution

Start from 16f2047, native tree 97c161ad77262cb09706a75a78ae4da4fd484e49.
The 42 unrelated paths stayed outside the study. Their Git listing order
manifest hashed to 0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2.
The [replay kit](uls-d/README.md) includes complete selected sources,
compiled trees, scripts, command records and [raw results](uls-d/results.tar.xz).

The system under test was the upstream Node ESM command in uuid 11.0.5,
MIT, revision 46ada3cbc4acdc907dd6924eaedcc2c53dc6095a. The release
archive matched [A](uls-a/protocol.md). The [50 inputs](uls-d/inputs.sha256)
include every source and test under src, the build scripts, licence,
metadata, configs and both launcher edits. The Node path used the
pinned TypeScript 5.0.4 compiler, Node 24.22.1, Node declarations
22.8.7 and undici-types 6.19.8. See [tool digests](uls-d/tools.sha256).
Each fresh build had 48 supplied and 77 generated or copied files.
Only the launcher and its distribution copy differed across builds.
The exact repair matched all 125 reference files.

The upstream bin script imports the compiled uuid-bin.ts module.
It passes arguments through process.argv. The receiver consumes the
version, name and namespace and expands DNS or URL. It calls v5,
which delegates encoding, namespace parsing, hashing, version and
variant setting and formatting to v35 and its helpers. The relevant
files are src/bin/uuid, uuid-bin.ts, v5.ts, v35.ts, parse.ts,
validate.ts, regex.ts, sha1.ts and stringify.ts under src. The command
prints the UUID or throws before printing. There is no network service
or durable store.

The equivalent edit awaited the import. The faulty launcher also
trimmed the arguments before importing. No receiver, helper or test
source changed. Each build passed the 19 upstream v35 tests and the
launcher syntax check. The isolated launcher delivered both nominal
requests to a stub. Direct receiver calls on all four inputs matched
the independent Python uuid.uuid5 predictions and the specified
invalid-input result. The stub never supplied integrated evidence.

## What crossed the boundary

The [audit output](uls-d/audit.txt) gives the complete results. Each
of the 16 arm and input combinations ran twice without instrumentation
and twice with a [loader hook](uls-d/probe.mjs). Both repetitions
agreed on stdout bytes, exit and error class and message. Traces
matched in order. Stack paths were outside the comparison.

| Input after v5 | Original, equivalent and exact repair | Fault |
| --- | --- | --- |
| `example.com`, `DNS` | `cfbff0d1-9375-5685-968c-48ce8b15ae17` | same |
| `café`, `URL` | `79d4db4c-73a9-5cec-bd37-4fc862e2120d` | same |
| ` example.com `, `DNS` | `ddd040ad-863e-5031-a4aa-df5d2da6056d` | first row UUID |
| `example.com`, ` DNS ` | TypeError Invalid UUID, empty stdout, exit 1 | first row UUID, exit 0 |

For example, the last input reached the process with both spaces.
The receiver saw ` DNS ` in the reference and `DNS` in the fault.
Only the latter became the DNS UUID before the v5 call. Both handlers
had consumed all remaining arguments. The trace then showed a throw
or a stdout write followed by exit. The uninstrumented calls confirmed
the outcome. The [diagnosis](uls-d/diagnosis.md) records why the
separate checks missed both cases. Expanding the launcher test to
space-sensitive values could catch this particular edit.

With the receiver withheld, syntax and all 19 library tests still
passed. The real invocation failed with ERR_MODULE_NOT_FOUND. Keep
the joint result unavailable. The [offline audit](uls-d/audit.py)
also rejected a substituted event history and a silently restored
module. Reversing those substitutions reproduced the original audit.
These controls exercised the audit, with no ordinary publication.

## What transferred and what it cost

Fifteen fresh native calls reproduced the exact arguments, statuses,
stdout and stderr of one analysis, one scope and one discovery attempt
per language from [A2](uls-a/matrix.tsv). Three further scope calls
tested the actual endpoints. JavaScript selection was unavailable.
The complete TypeScript production set stopped at the type export in
index.ts. The separate 22-file Node selection excluded that barrel and
browser variants. It yielded 28 name edges, including v5 to v35.
The only named function in uuid-bin.ts was usage. No edge touched that
file. The emitted code executed a top-level call that the report missed.
No narrower scope can qualify the excluded files.

Four builds took 7.73 seconds summed across calls. The 64 integrated
invocations took 5.02 seconds including 2.38 for the 32 uninstrumented
calls. The 18 native commands took 13.95 seconds. In total the logs
cover four builds, 99 Node checks or observations, and 18 native
commands. These timings describe this Linux container only.

The two-line caller became two lines for the equivalent edit and three
for the fault. The repair restored both lines. The 289 physical lines
of experimental code include both complete changed callers, 111 lines
of orchestration, 33 of instrumentation and 140 of audit. The 450-line
cap held. No hand-written integration assertion disappeared. Product
code, adapters, callers, tests and dependency locks had zero net change.
The compiler, hooks, fixtures and independent Python oracle remain
external research costs. No compression or adoption claim follows.

## Decision and next gate

Keep the real command as a negative control for isolated evidence.
The experiment supports the value of checking an actual crossing
under 7.1–7.3 and 9.3. The observer supplies the connection manually.
Lesscode did not derive, check or guard it. Browser builds, CommonJS,
npm installation, other commands, cross-process protocols and deployed
platforms remain outside scope. No solver ran. The
[provisional design](../../../.kiro/specs/unified-language-support/design.md)
needs a smaller trial of how an ordinary attempt identifies its actual
calls, tests and observations before any implementation decision.
