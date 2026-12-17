# R310 · The planner knew coverage early but three full previews cost too much

**Revise.** The disposable native probe identified unavailable Python
observations in 71 ms. It distinguished 207 proposed mutations from
one on identical inputs. The full preview took 7.480 seconds. Three
of four commands missed the five-second target. Keep the coverage
decision independent of mutation enumeration. No language gained
observation support.

- Written 2026-12-17 at 12:32 UTC. Setup began at 12:22 UTC.
  The four commands ran from 12:27:44 to 12:29:56 UTC. Offline
  verification finished at 12:30 UTC.
- H-ULS-J follows [R309](01-python-cursor.md). Bounded design
  validation under the [protocol](uls-planning/protocol.md) at
  0cd6c2a and [frozen probe](uls-planning/probe.sha256) at 90cd87a.
  [Accounting amendments](uls-planning/cost.md) made during the run.
- [Criteria 1.3, 3.4, 4.2, 6.3–6.5 and 8.1–8.5](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the [decision](../../../.kiro/specs/unified-language-support/design.md#reviewed-planning-decision).
  Only requirements have approval.

## What could disprove the proposal

The planner might expose coverage and exact job differences together
before any project command at acceptable cost. Reject a missing
observation, changed SG56 decision, silent expansion, execution or
budget overrun. Require every complete preview within five seconds.
R309 already persisted a gap. The added value would be eliminating
a manual comparison of the two maps before committing to a run.

## Frozen comparison

Use the [inputs](uls-planning/inputs.sha256), [tool and specimen hashes](uls-planning/frozen.sha256)
and [replay steps](uls-planning/README.md). The engine at 75bb9b5
used its locked Rust 1.98.1 dev build, embedded Python and Rust packs,
Git 2.39.5 and pinned Z3 4.8.12. The Python 3.11.2 controller ran
offline. One nextest 0.9.143 missing-solver control passed. This was
an isolated build, with no production edits or dependency changes.

- Use the R309 itsdangerous 2.2.0 original reviewed history. Keep
  eight product files, serializer tests, policy, build metadata,
  observer and projection. Copy only the ordinary original function
  map onto the same frozen source set. Compare against both historical
  receipts. The five stored test and verdict combinations remain
  separate from the provider decision.
- For [SG56](../2026-12-16/01-installed-thresholds.md) reconstruct
  the policy and step from 965b155 with the archived domain projection,
  Cargo inputs, eight sources and measure suite. Use the same review
  with Z3 available and absent. Change only the main file's reviewed
  crossing flag in a separate history. See [fixture revisions](uls-planning/fixture.txt).
- After normal declaration review and input freezing, the
  [probe](uls-planning/decision.rs) selects the existing adapter
  only with effects and complete pair coverage. It retains the
  obligatory legacy record even when no provider qualifies. Run
  solver preflight separately. Reuse the native [selector and generator](uls-planning/sites.rs)
  on the unannotated scope, comparing sites and job identities
  independently of their ordinal numbers. Return before fault_run.
  No test cache identity, solver query, specimen command, mutation
  execution or submission was needed.

## Measurements and adverse evidence

[Archived commands and outputs](uls-planning/records.tar.xz) give the
[following results](uls-planning/audit.txt). Selection time starts
at run_plan and includes input preparation. Wall time includes process
startup, preflight, enumeration, comparison and writing the result.

| Input | Selection ms | Wall s | Sites | Jobs | Provider and tool |
| --- | ---: | ---: | ---: | ---: | --- |
| Python, reviewed and ordinary | 71.186 | 7.480 | 327 vs 3 | 207 vs 1 | None, Z3 verified |
| Rust, original | 113.460 | 5.725 | 43 | 19 | SG56, Z3 verified |
| Rust, tool withheld | 83.532 | 4.473 | 43 | 19 | SG56, preflight blocked |
| Rust, crossing | 201.075 | 5.775 | 43 | 19 | None, Z3 verified |

**Python.** The baseline, run configuration and obligation matched
R309 byte for byte. All eight locations lacked coverage for return
or error, stream cursor and signer selection. The historical fault
passed 41 tests and was accepted. The added assertion refused it and
the repair passed 42. The research controller preserved these outcomes
manually. Native planning did not establish the cursor difference.

The two maps selected identical sites and the same argument swap
in serializer.py. Seven omitted files added 324 sites and 206 jobs.
The ordinary map explicitly selected none there. All 115 previously
completed sparse jobs and the one ordinary job matched by number
within their own map, site, operator and changed-file digest. The
92 other sparse jobs are predictions. The smaller selection contains
99.5% fewer jobs but covers less. This is neither a saving nor a
reason to normalize away an omitted entry.

**Rust.** The covered and absent cases retained byte-identical
obligations, including eight covered pairs, ten observations each,
the 4,109-case domain and mandatory solver. All three selections
were identical. With a crossing at src/main.rs, that pair reported
an unverified crossing and seven others lacked the original reviewed
main pair. The current model needs the complete set. No provider
qualified despite a verified solver. No new SG56 execution or
equivalence claim follows.

## Cost, verification and limits

Three commands exceeded five seconds by 49.6%, 14.5% and 15.5%.
The four commands consumed 23.454 of 120 cumulative execution seconds,
each under 30 seconds. The wall interval was 132 seconds including
pauses to inspect failures and amend accounting. There were no
repeated selections. The R309 obligation timestamp falls in the same
second as launch, less than 0.333 seconds later at archive precision.
The new selection time is internal. Its JSON became available only
after enumeration. Neither a faster notification nor a saving of the
240-second timeout was demonstrated. One run per case in an
unoptimized build cannot isolate the cost of each stage.

The [setup log notes](uls-planning/decisions.md) and
[audit amendment](uls-planning/cost.md) explain the early exits.
The original evaluator checked cost first. The audit copy checks the
same controls first and records the failed cost separately. Two
archive audits matched the final transcript. [Three altered copies](uls-planning/challenge.txt)
failed on a fabricated provider, substituted mutation hash and
false solver verification. Scratch reached 937,744 KiB.

The two Rust inserts plus the timer used 55 physical lines.
Executable study files used 356 lines including insertions and
build glue. Counting all 17 added patch lines and 24 replay command
lines gives 397 against the 400-line ceiling. The timer is already
in the build glue. Six reused native files for obligations, preflight,
planning, Rust eligibility, selection and job preparation total 1,266
lines, excluding their dependencies. No existing code was removed.
The manual fixture, history import and extra enumeration remain costs.
No compression, platform qualification or adoption follows.

## Consequence

The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
stays at **revise**. Reject mandatory full enumeration as a prerequisite
for communicating coverage. Keep the required solver decision separate
from availability. If an independent check will execute, bind its
actual selection to the reviewed snapshot and reuse that selection.
An early indication of differing map entries alone cannot establish
different jobs. The caller-visible effects, binding, end-to-end
repair and installed paths remain open. No follow-up run is implied.
