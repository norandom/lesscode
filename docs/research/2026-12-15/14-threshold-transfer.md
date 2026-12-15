# R289 · One comparison for strict and inclusive trial thresholds

**Proceed for bounded trial thresholds on Linux x64.** The
[gate decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg56-decision--2026-12-15)
covers the reviewed comparison and effect checks. Production remains
pending. Executed 2026-12-15 13:23:02–13:44:40 UTC. The reviewed repeat
ran 13:38:55–13:44:40 UTC. Written and reviewed at 13:46 UTC.

The Rust prototype found a wrong verdict that passed the entire original
measurement suite and the native fault check. A new regression rejected
the fault before solving. Sharing the exact integer comparison removed
22 production tokens after charging all five call sites.

Exploratory SG56 under [requirements 1–3, 5.1, 8 and 10](../../../.kiro/specs/solver-guided-reduction/requirements.md)
and the [transfer conditions](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#effect-coverage-transfer-test).
The [protocol](sg56/protocol.md) froze at 5140161 on 2026-12-15 at
13:23:02 UTC. SHA-256
`9272a28fc5b2527469b604571c9dd1d2754948d4728b45129691ad2363bacbed`.
The original 42 unrelated paths retained their checksum-list digest
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.

## Hypothesis and falsification

[R288](13-rust-reply-criterion.md) recognized a fixed repair loop.
Could a Rust interpreter instead follow the actual expressions in two
versions of a different decision, detect an otherwise missed defect,
and support a worthwhile consolidation? Reject on a lost effect,
unreproduced assignment, unsupported query, false acceptance, a missing
native check, growth or no removal of duplication. Use one repair and
retain the original baseline. The trial budget was two hours including
setup, ten minutes per arm and ten seconds per solver call.

## Discovery and scope

The initial 6,112-file inventory covered nested builds, tests, research
and tools. Native Rust provides the CLI and fault driver. The separate
model crate links native for task checks and has its own binary, lock
and integration tests. Java, TypeScript and Python target adapters and
the C and C++ research fixtures do not implement this decision. The
Go Dagger module and release workflow are outside this Linux experiment.
The dashboard vocabulary depends on parsing and normalization. Endpoint
waiting includes time and network effects. Neither offered as direct
a removable duplication with an independent deterministic check.

On the MIT Lesscode tree, [measure.rs](../../../model/src/measure.rs)
lines 95–132 compare integer shares for verdicts. The same strict
comparison at line 151 stops calls once failures exceed one fifth.
[The command](../../../model/src/main.rs) reads the resulting counts,
prints lines, optionally writes JSON and returns the verdict exit.
The guard runner also consumes measurement counts. The request,
billing, judgment, failure and reporting paths must stay fixed.
There is no new dependency in the candidate. Keep threshold comparisons
exact by widening before multiplying. The [candidate](sg56/variants.py)
uses one Ordering result and explicit strict or inclusive tests.

## Method and coverage

- Run [the original measurement suite](../../../model/tests/measure.rs)
  on the full crate with its native path dependency, including local
  stub command tests. No external model. [Setup](sg56/setup.sh) also
  extracts the intact decision module, original request, error and
  repair modules, task types, exit constants and nine unchanged tests
  for fast mutation runs. A supplied [observer](sg56/observer.rs) calls
  the real measurement and reporting methods. The two test scopes are
  scored separately.
- [Select the four functions](sg56/plan.sh) in the combined eight-file
  scope. The first discovery seed alone planted no mutations. Both
  verdict and measure had nine noticed mutations in the expanded plan.
  The pack planted none inside the two arithmetic helpers. The Rust
  [adapter](sg56/main.rs) requires the modeled decision before checking
  Z3 availability. Missing and wrong Z3 blocked before editing and
  retained the identical required plan. The native checker runs the
  generated criterion after the ordinary checks.
- [Lower](sg56/lower.rs) both versions independently. The same interpreter
  reads constants, bindings, helper arguments, widened products,
  comparisons, short circuiting, supported returns and the loop stop.
  Line and column locations travel with operations. The caller before
  and after the predicate, fixed report code and types are invariants.
  The Rust observer and [independent projection](sg56/domain.rs) supply
  the event and presentation contract. No candidate template or
  candidate-specific formula supplies the comparison.
- [Build and compare](sg56/compare.rs) committed inputs in separate
  locked offline builds. Repeat the original. Require each prediction
  to equal its own complete record. Compare verdict, explanation,
  text, JSON, exit, ordered requests and judgments, counts, stop and
  stderr. Record concrete differences before lowering. Incomplete
  coverage withholds the query. The finite query asks for an input
  index whose two complete record IDs differ. Recheck the encoding
  from observations, invoke Z3 4.8.12 and replay SAT on fresh processes.
  The [archive auditor](sg56/audit.py) independently rebuilds the
  partition and verifies every query row and replay.
- The 4,109 unique inputs comprise 3,962 count tuples for trials
  0–6 and 20 in both modes, 20 high u32 product cases and 127 scripted
  histories through six calls. The zero-trial case exercises the library.
  The CLI rejects zero. Impossible counts are excluded. Scripts start
  with no requests. Each call fails or passes immediately. Repairs
  within one call and arbitrary transport errors stay outside the proof.
  The five and twenty trial corpus excludes the distinguishing cases.

## What failed and what changed

The initial full offline build lacked genai. Fetching the locked packages
restored it. Resolving the small harness from scratch hit a withdrawn
serde version. Reusing the existing lock preserved it. The isolated
discovery copy initially lacked the pinned loader and native binary.
Copying both restored the original runner. A Rust path type error blocked
compilation until the path was passed by reference. A fail-fast negative
test run skipped seven tests. We reran the entire suite with fail-fast
disabled. The archive retains these logs.

First control 48eab20 treated one completed trial as none via `ran <= 1`.
All 18 original tests passed. Seven records changed. The mutation from
`<=` to `<` survived, so the first control failed the prediction that
all ordinary checks would pass. The [dated amendment](sg56/amendment.md)
froze a second literal control before execution. Changing `ran == 0` to
`ran == 1` also changed the library boundary at zero. No test or budget
changed between the unprotected attempts.

Independent review of the first pass identified two gaps. The output
probe was refused, but its stderr was only logged. The protected
selection bound new tests while retaining the old native plan report.
The [reviewed repeat](sg56/recheck.md) added a stderr comparison and
fresh replay, the [observer pin](sg56/pin-io.rs), and a new native plan
after the tests-only commit. It also replaced assertion exits at
publication with explicit refusals, challenged both predictions with
the same wrong complete record and split routines that exceeded Kiro
limits. The original source and held-out edits stayed identical.

## Evidence and results

| Reviewed check | Result |
| --- | --- |
| First fault 24da6aa | 18 original tests passed. Mutation and solver refused. SAT with seven differences. Index 4 changed an accepted answer after repair into no verdict. |
| Literal fault 1975c0c | 18 original tests and all seven ordinary checks passed. Only the criterion refused. Ten differences. SAT at index 5, input [1,0,0,1,1]. One quick trial succeeded after repair. The faulty report changed “good enough so far” to “no verdict” and exit 0 to 3. |
| Pin 70873e5 | The [regression](sg56/pin.rs) covers zero, both positive witnesses and the shortest positive case. The protected full suite passed 19/19 on the original. Both faults failed only the new test. Native b168dbe and ed39a5d stopped before solving. |
| Clean and renamed helper | Both matched 4,109 records and returned UNSAT in direct checks. |
| Unexplained write, output, branch, early return | All four compiled. The interpreter withheld each query at the change on line 103. Early return changed 3,279 records. The fresh output replay at index 0 captured three diagnostic lines on the step and none on the base. Both regressions failed protected fixture tests. |
| Shared wrong prediction | Both arms received the same incorrect record at index 0. Independent concrete validation stopped the comparison before solving. |

The separate SG37 replay used the original R268 source and tests.
Removing the key changed 56 of 441 cases and clearing findings changed
314. A third-event deletion was visible only off that panel. The wrong
slot returned SAT. Clean, rename and reordering returned UNSAT. The
archived SG36 pin audit verified the distinct recovery on protected
tests. The earlier grouping-only criterion remains disallowed.

## Repair and publication

The repaired step 09c1960 passed all eight native checks and the full
19-test suite. Both the repair and a fresh check of the identical commit
returned UNSAT and zero differences. The original mutation run killed
18 faults, two survived and three were invalid. The two survivors
changed the observer's success branch and answer text. The new fixture
test killed both. On the repaired step 20 were killed, none survived
and three remained invalid. Invalid mutants contribute no detections.
The refreshed native plan ran the original source with the new tests.
The base half of step check still ran the original tests. Their hashes
begin 11f11b14 and 078e385b respectively.

The Rust adapter captures each invocation under a new attempt.
[Publication checks](sg56/publish.py) used isolated snapshots with
empty ledgers. Each append wrote one line and its repeat left the
line unchanged. Native guard accepted 9a1b30f and d9c1bef. Eight
challenges at both record and guard covered missing or changed output,
a substituted SAT query, stale attempt metadata, a fault receipt, a
changed capture, the entire previous attempt and interruption before
completion. Four further record probes checked absent and substituted
evidence before the first append. All 20 returned explicit refusals.

## Whole replacement cost

| Scope | Before | After | Change |
| --- | ---: | ---: | ---: |
| Arithmetic helpers, tokens | 108 | 66 | −42 |
| Rest of measure.rs, including the five calls | 1,428 | 1,448 | +20 |
| measure.rs, tokens | 1,536 | 1,514 | −22 (1.43%) |
| Isolated step, tokens | 3,718 | 3,696 | −22 (0.59%) |
| Isolated step, nodes | 2,868 | 2,851 | −17 (0.59%) |
| All 20 model source files, tokens | 28,701 | 28,679 | −22 (0.077%) |
| All model source files, nodes | 22,417 | 22,400 | −17 (0.076%) |
| Physical lines in model/src | 4,252 | 4,247 | −5 |
| Kiro file code lines | 3,482 | 3,479 | −3 |
| Kiro routine statements | 975 | 974 | −1 |
| Sum of routine cyclomatic counts | 404 | 403 | −1 |

One helper now owns the four widenings and both products. Five callers
still name their boundary. The native density command reports marginal
and exits 1 under its independent 400-token, 20% token and 10% node
thresholds. Keep that result separate under the existing
[target-relative rule](../../../.kiro/specs/solver-guided-reduction/acceptance.md#target-relative-usefulness).
No further consolidation is justified here.

The [grouped measurements](sg56/metrics.sh) cover all model sources
together, those sources with six test and support files, the native
lifecycle and tests, the isolated sources and tests, and each research
language. Production call edges fell from 354 to 352. The 26-file
group went from 696 to 694. Static edges cannot verify shell,
subprocess or file crossings. The actual calls and Git receipts cover
those separately. [Absolute counts](sg56/cost.py) include every model
source path once. The external test and research code remain separate
from the production comparison.

## Replay, review and limits

[Receipts](sg56/receipts.tar.xz) SHA-256
`3b08cb90ae47b483a99a898c3280cca19296523b2219b21ec9721f0f75532cdd`.
All 926 checksums and both audits passed after extraction. The archive
includes first and reviewed runs. Each a/history.bundle contains source,
test, publication and adverse commits. See native for plan and mutation
receipts, out for per-arm sources by digest, operations, full records,
queries, answers and replays, and a for the plans, decisions and
published snapshots. See reviewed/full-*.log for the complete original
crate tests. The metrics directory contains the separate scopes. The
concatenation diagnostic loses module roots and is excluded from totals.

From the root use the pinned SG20 Docker image, cargo-nextest 0.9.152,
lesscode-core 2.5.1, Git, Python 3 and the SG28 setup downloads. The
[replay wrapper](sg56/replay.sh) collects the commands in execution
order. We ran the stages with a shared locked dependency cache and
the reviewed [sequence](sg56/sequence.sh) from the same Git baseline.
The standalone wrapper was syntax checked. Fresh Git identities can
vary. Compare source trees, test trees, complete results and solver
answers. For the archived evidence alone use a fresh directory.

```bash
g=docs/research/2026-12-15/sg56
v=$(mktemp -d "$HOME/.cache/lesscode/sg56-audit.XXXXXXXX")
tar xf "$g/receipts.tar.xz" -C "$v"
(cd "$v" && sha256sum --quiet -c SUMS)
sha256sum --quiet -c "$v/sources.sha256"
python3 -B "$g/audit.py" "$v/first"
python3 -B "$g/audit.py" "$v/reviewed"
python3 -B docs/research/2026-12-14/sg37/audit.py "$v/sg37"
```

The checked-in research support adds 1,159 Rust, 385 Python and 371
shell lines, plus the research lockfile. The isolated test change
added 38 lines including the observer test. User code would not need
this apparatus to call the comparison helper. Reusing the interpreter
requires an appropriate contract and independent validation. The
initial Kiro baseline measured 765 of 769 files, with 631 existing
errors and four parse failures. The changed check measured 11 of 11
selected files with zero errors and warnings. Shell was outside it.

The independent reviewer checked 20,545 records over the original,
two faults, repair and repeat using separate integer threshold
calculations. All seven verdict variants occurred. Review confirmed
the rebuilt test plan, 220 Git build inputs, stderr replay, both pins,
all solver partitions, publication and cost. The decision was
**proceed** within these bounds. See the [review and inherited gates](../../../.kiro/specs/solver-guided-reduction/research-loop.md#group-review-after-sg56).

The agent selected the responsibility, supplied the projection, wrote
the edits and pinned the witnesses. The adapter binds a trusted local
serial run. Outside the recognized expression and fixed effect boundary
it can decline even a valid edit. Manual selection, a disposable
Python harness, an installed guard without the adapter, an independently
developed observer for another target and packaging all need separate
work. This result gives no guarantee for arbitrary Rust or untested
inputs. No product file, shipped binary or user test changed.
