# R288 · Rust reproduced the bounded reply check

**Keep the prototype gate at revise.** Rust predicted each arm's
behavior, reproduced a missed fault and verified the known repair on
399 histories. It reads a small part of the source. We still supplied
the meanings of the loop, helpers and events. This trial established
neither general extraction nor a useful new reduction.

Completed exploratory SG55 on 2026-12-15, 12:51:29–12:56:09 UTC.
Written at 13:00 UTC. See [requirements 2 and 10](../../../.kiro/specs/solver-guided-reduction/requirements.md#2-derive-and-challenge-the-model)
and the [group review](../../../.kiro/specs/solver-guided-reduction/research-loop.md#group-review-after-sg55).

## Hypothesis and falsification

After [R287](12-reply-builds.md), could the ordinary check run the
entire reply criterion in Rust without calling the Python criterion
or parser? Reject the claim on a single prediction error, an unexplained
effect reaching the solver, an unreproduced witness, a different solver
exchange, acceptance of any earlier adverse control or loss of the
clean publication. An additional guard had to produce its own distinct
behavior on compiled code. All controls were known before execution.

## Frozen inputs and method

The [protocol](sg55/protocol.md) froze at 46875e3. Its SHA-256 was
`168a971dfdd45b4681c3d4a38db7e6eaa91e22299d84a50bfe1792d8640da79a`.
The 42 unrelated paths retained R287's checksum list digest
`0628964e4e45a00ab2ff6fe6e37ff314e9af46d17248ee47a12c3f97d77b0dd2`.
One serial Linux x64 trial, 25 minutes, no harness repairs used.
Builds, plans and checks had 900 seconds each, probes 30 seconds,
Z3 ten seconds per call and one witness request on SAT. No sampling.

We reused the MIT Lesscode specimen at 5447a31, [SG49 inputs](07-generated-criterion.md),
reviewed profile, supplied observer and the pinned [Rust 1.98.1 container](../2026-12-14/sg20/container.sh).
The [assembly](sg55/build.sh) checks R287, takes its actual Rust engine
and lock and binds the fixed source to the adapter. The ordinary check
mount excluded criterion.py, lower.py and both parser modules. Python
remained in setup, the [external test driver](sg55/driver.py), probes
and scoring. The driver pauses the Rust process for controls. It does
not supply a prediction or verdict.

The [model](sg55/model.rs) reads each repair.rs separately. It recognizes
equality or inequality against Complete, CutOff or Refused, the exact
nonblank test and two ways of reading the last attempt's reasons.
The fixed loop has already appended that attempt. All other bytes must
match the reference. The handwritten model follows requests through
judgment, attempts, repair_request, failure or termination. It assumes
the supplied observer represents the public behavior.

The [criterion](sg55/criterion.rs) enumerates all seven events at lengths
one through three. It repeats the baseline, checks predicted requests,
judgments, attempts, result and payload against each executable, and
encodes the predictions. SG53 recomputes the relation from fresh execution
before solving. Both Rust paths share an encoder. The independent check
here is byte comparison to R287's Python queries and results.

## Evidence and results

[Archive](sg55/receipts.tar.xz) SHA-256
`2214a327d1cf531cebd699f4d1704352cfa06ac449290d7c49535508d352748e`.
All 287 entries checked. See results for nextest, plan, source fault
and ordinary check logs. See out/inputs.bundle and out/cases.bundle for
Git history. The start and attempt files under live give the full plan,
revision, source and test IDs. live/1 and live/3 include both parsed
rules, predictions, observations, value tables, SMT-LIB, stdout, status
and replay receipts. The three Z3 4.8.12 exchanges matched R287 exactly.

| Check | Observation |
| --- | --- |
| Plan f99ac37c | Seven rows matched. The tests noticed ten faults in with_repairs and missed one. Absent and mismatched solver probes blocked before editing. |
| Fault 451e0a6 | Ordinary tests and source fault checks passed. SAT with 77 differences, none in the initial five-event alphabet. Witness 198 replayed as [2,6,2]. The criterion refused. |
| Protected plan 097f0b4a | The test change at ca69d06 required a new plan. Pinned a2b3366 failed the regression before criterion builds or Z3. |
| Repair b53cc85 | Same protected plan. All 399 records agreed. One UNSAT call. Both arms had zero prediction errors on both comparisons. |
| Separate CutOff equality | Predictions matched all 399 compiled records. They differed from the fault on 189 histories and the repair on 140. No solver call. |

The shortest divergence was [6,0], index 49. After the unrecognized
stop on “violet”, the baseline asked the original question again.
The fault sent a correction request containing the rejected answer and
reasons. Both could end with “blue”. Comparing only the final reply
would miss the second request. The [additional probes](sg55/model_test.py)
refused a changed helper, added output, first-attempt lookup and removed
nonblank test. These four were direct model probes. See out/model.log
and out/extra.

All 19 build, 21 solver input and 17 completion probes blocked. The
[comparison](sg55/compare.py) checked both ordered records per history,
the relation and the three exchanges against R287. We also checked all
seven input blobs per arm against Git and all 48 captured file hashes.
Record appended once and repeated unchanged. Guard accepted e8855bf.
Native 849304f matched the tree and ledger. All 29 publication cases
preserved ledger absence or bytes over 56 record and 29 guard refusals.
These include the original substituted query on two parents and the
interrupted retry on the accepted revision. See out/decisions.log,
out/publication.log, live/4 and results/native.log.

## Replay and cost

Check SUMS inside the extracted archive and out/harness.sha256 from
the repository root. With R287's setup prerequisites and a fresh path,
the [replay script](sg55/replay.sh) assembles the stages below. We ran
the stages using the group's existing setup downloads and compatible
build caches. We checked the wrapper syntax separately. Compare Git
trees, observations and solver exchanges across runs. Local commit
times and hashes may differ.

```bash
export TRIAL="$HOME/.cache/lesscode/sg55-replay"
timeout 1500 bash docs/research/2026-12-15/sg55/replay.sh
(cd "$TRIAL/run/sg46" && sha256sum --quiet -c SUMS)
python3 -B docs/research/2026-12-15/sg55/compare.py "$TRIAL/run/sg46" "$TRIAL/run/r287"
```

[Collection](sg55/collect.sh) preserves the executed engine, Python
support and grouped scope-calls-v2 measurements from lesscode-core
2.5.1. The files, pack hashes and edges are under out in each archive.

| Measured group | Files | Functions | Call occurrences | Edges | Module hops |
| --- | ---: | ---: | ---: | ---: | ---: |
| R287 Rust engine | 12 | 81 | 156 | 268 | 51 |
| R288 Rust engine | 14 | 94 | 175 | 301 | 63 |
| R287 Python support | 13 | 70 | 274 | 253 | 73 |
| R288 Python support | 14 | 58 | 175 | 209 | 67 |
| Native lifecycle and tests | 14 | 97 | 146 | 206 | 55 |
| Each base and the unprotected fault | 6 | 13 | 22 | 6 | 2 |
| Each protected step | 6 | 13 | 23 | 6 | 2 |

The assembled Rust scope grew from 1,472 to 1,721 physical lines
including 254 new lines and five fewer lines in bind and completion.
Python support went from 1,255 to 1,038 after removing 378 lines from
the execution path and adding 161. Together these scopes grew by 32
lines, about 1.2%. SG55 also added 77 shell lines. Earlier research
remains in Git. These static groups do not resolve process calls,
shell assembly or every Rust include. The runtime logs and Git blobs
check those crossings separately. Kiro measured five changed files
against 46875e3 with zero errors and two repeated-path warnings.
The full baseline had 631 errors and four parse failures. Shell and
scratch assembly were outside the changed check.

## Limits and decision

The specimen's known repair inlines one binding. The declared source
went from 2,001 to 1,995 tokens and 1,591 to 1,588 nodes, about 0.30%
and 0.19% smaller. The source lost one physical line and the regression
added 15. The generated declaration adds 53 outside those counts.
There was no new target-specific benefit to justify adoption.

Keep the [gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#bounded-rust-reply-criterion--2026-12-15)
at revise. Exact matching cannot explain new effects or derive the fixed
helper semantics and source spans. The local writer, toolchain and
serial store are trusted. The separate verifier covers the [R282](07-generated-criterion.md)
substitution in this trial. The installed guard still has that gap.
No production, packaging, search strategy or target qualification changed.
