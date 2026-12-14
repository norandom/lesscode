# R275 · The same Rust invoker refused a faulty Java iterator edit

**Selection and sealing transferred to a JVM observer on Linux.** The
same executable used in [R274](33-invoker-publication.md) published two
clean attempts, refused a stale source and withheld a faulty edit even
when its submitted verdict said accepted. The [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#java-publication-result--2026-12-14)
remains at **revise**. Java record and guard remain open.

Written 2026-12-14 at 22:00 CET. Setup began at 21:55:51. The primary
cases ran 21:57:30–21:57:37, the additional challenge finished at 21:58:02
and a fresh execution ran 21:59:11–21:59:36. This completed exploratory
[§9](../../../.kiro/specs/solver-guided-reduction/requirements.md#9-qualify-each-target-independently)
trial reuses [SG8](../2026-12-13/11-java-iterator-transfer.md). The
[protocol](sg43/protocol.md) preceded execution. All controls were known.

## Hypothesis and falsification

Changing the producer and validator should suffice to publish selected
evidence for the existing Java iterator guard. Reject this claim if the
invoker must change, any clean case fails, the JVM and supplied model
disagree, or a stale or behavior-changing case publishes. The first
faulty submission carried a refusal. [An additional control](sg43/challenge.md)
changed that verdict to accepted and refreshed the corresponding hashes.
The public behavior and queries stayed fixed.

## Frozen inputs and method

MIT lesscode 60be0c192af13d961a4c4242719ebb6389e5e334 supplied the SG42
binary. No unrelated working edits entered this trial. Its SHA-256 was
`591b61ec8e5b37c876beafb4f78812cbd39ac47aa5ce3d300616d4e39b5467ce`
in both runs. [Setup](sg43/setup.sh) verified Apache Commons CSV
2bd66bf181d44ffc92806f585d3955e915666f7f, the entire src/main/java tree,
parser, Commons IO 2.22.0 and the original GuardReplay.java. The Apache
projects use Apache-2.0. All edits were in disposable copies.

The Maven project supplied 12 production Java files. The [SG8 observer](../../experiments/state-consolidation/iterator-discovery/GuardReplay.java)
creates a parser for two records, oak and elm, then calls the iterator.
hasNext may cache a record. close changes the lexer's state. next must
throw after closure even when a record is pending. The observer retains
the initial count, each returned value or exception class and the count
after every event. Exception messages and arbitrary CSV input are outside
this contract. No Maven suite or ordinary Java step ran.

- The pinned Temurin 21.0.13.1 image compiled original, redundant
  parentheses and the planted guard that permits a pending record after
  closure. The invoker ran inside that offline image with neither python
  nor python3 on PATH. The separate Python audit ran afterwards.
- The [model driver](sg43/model.rs) reused SG8's expression function
  verbatim with supplied guard predicates and transitions. Rust 1.98.1
  built it. Native Z3 4.8.12 from SG42 replaced SG8's 4.13.3 for this
  run. Each length had a bounded difference query. Separate ground
  expressions predicted every history. No sampling. Allow 30 minutes,
  two harness repairs, 60 seconds per solver call and 180 per invocation.
- [Validation](sg43/validate.sh) checked source, class, tool and query
  pins, reran both JVMs and Z3, and compared the full ordered traces.
  [Encoding](sg43/trace.awk) checked event order and combined output and
  count as base-32 digits with the history length fixed. The offline
  [audit](sg43/audit.py) also checked the exact SG8 difference set.

## Results and costs

| Histories by length | 0 | 1 | 2 | 3 | 4 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Histories per arm | 1 | 3 | 9 | 27 | 81 |
| Clean differences | 0 | 0 | 0 | 0 | 0 |
| Planted differences | 0 | 0 | 0 | 1 | 7 |
| Planted difference query | UNSAT | UNSAT | UNSAT | SAT | SAT |

Each arm matched all 121 predictions. The clean queries were UNSAT.
Separate JVMs reproduced the known shortest difference after hasNext,
close, next. The original threw NoSuchElementException and the faulty
version returned oak. Both retained record number one. The witness came
from the known census. No automatic witness generation is claimed.

Five distinct attempts yielded two clean publications and three refusals.
[The positive submission](sg43/positive.sh) failed on JVM disagreement.
Changing a pinned source while retaining compiled classes failed the hash
check. The fresh run reproduced the eight histories and identical baseline
trace. It did not increase the specimen count.

No production change or new reduction. The parentheses are a control.
Scope graphs group the 12 Java sources with the observer on each arm
(230 recognized functions), three Rust sources and two offline Python
audits separately. Only execution checks the process boundary. Research
added 90 Rust, 99 Python, 225 shell and 24 AWK lines. Shell and AWK have
no scope pack. The combined Kiro 1.1.0 check for Tasks 182 and 183 measured
six files at +278 statements and +412 lines with zero errors or warnings.
The full baseline already had 631 errors and four parse failures.

## Reproduction and limits

Run [verify.sh](sg43/verify.sh) from the root with a new absolute scratch
directory as its argument to audit the [archive](sg43/receipts.tar.xz).
SHA-256 is `a0346e41d627500045fcbe66572089dc2fecac95ba7970c8e8aabd4d4899172b`.
It holds the first run's plans, hashes, queries, traces and decisions.
For full execution keep TRIAL set to the SG42 directory after its
[run](sg42/run.sh) and run `bash docs/research/2026-12-14/sg43/run.sh`.

Inline review found that the producer still supplies the verdict,
the predicate is manual and the validator uses Bash and AWK. The JVM
oracle covers a single protocol. The shared invoker handles these two
targets, while the SG41 record and guard still assume the reply layout.
No installed, mixed-project, platform-wide or other language claim follows.
