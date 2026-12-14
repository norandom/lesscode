# R272 · Rust replay caught a consistent wrong answer

**Advance to a Rust record and guard experiment on the same pair.** The
[SG40 verifier](sg40/replay.rs) rejected a changed request even though
observations, predictions, repeated baseline and solver value table all
agreed. Both clean attempts passed without consulting saved successful
outputs. The [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#declared-replay-result--2026-12-14)
remains at **revise** for production.

Written 2026-12-14 at 21:28 CET. Setup began at 21:23:46. Checks ran
21:25:30–21:27:49. Final archive replay finished at 21:28:29. This completed
exploratory follow-up to [R271](30-selected-attempt-binding.md) tests
[§5.1 and §10](../../../.kiro/specs/solver-guided-reduction/requirements.md#10-validate-the-observable-effect-boundary).
The [protocol](sg40/protocol.md) preceded execution. Controls were known.

## Hypothesis and falsification

A declared corpus and independent executable replay can replace equality
against the previous successful run on this repair. Reject that claim if
either clean attempt fails, the consistent error escapes replay, or any
prior refusal changes. Keep the existing smaller repair as the positive
control. This verification trial proposes no further code reduction.

## Frozen inputs and method

MIT lesscode 5a9aa2e240cccf47fadc216cbe87b1209b652ee1 supplied the
[SG39 setup](sg39/setup.sh), checksum-pinned SG38 Git bundle and fixed
declaration. Unrelated local changes were outside the inputs. The Linux
SG20 container used Rust 1.98.1, the existing SG22 Cargo lock, released
lesscode-core 2.5.1, nextest, the SG38 tree-sitter wheels and Z3 4.8.12.
The serial invoker had two hours, 900 seconds per check and ten seconds
per solver call. Exhaustive histories need no seed.

After setup and historical audit, the prior successful files were moved
outside the container mount. The retained current.json supplied only the
base, candidate, plan and declaration identities to the patched invoker.
The failed criterion and archived Git deltas supplied negative controls.
The [patch](sg40/sg39.patch) removes the former success oracle.

- [Validation](sg40/validate.py) checked the declared scope, tests,
  criterion command, tool hashes, successful native checks, improvement in
  both dimensions and proof identities. It rebuilt 5447a31 and 0b4af29 from
  Git separately from the producer. It repeated source lowering and effect
  comparison using SG38's parser and recomputed predictions with its interpreter.
- Rust enumerated all seven symbols at lengths one through three, rebuilt
  the value IDs and exact difference query, and compared the complete ordered
  public records of both compiled drivers with the submissions. It repeated
  the baseline and ran the pinned solver on the validated query.
- [Controls](sg40/probes.py) replaced the system field in every request,
  including the interned values. This preserves the equality relation and
  the original UNSAT query. A second case substituted an unrelated contradiction.

## Results and costs

Both native checks passed all eight checks including tests and faults.
Both replayed 399 histories per arm with no differences. Both regenerated
queries returned UNSAT in that finite domain. The consistent substitution
failed on the first baseline history, [0], with submitted system value
`wrong` versus actual `pick`. The unrelated query failed reconstruction.
Neither reached a new seal. The six earlier malformed sets also failed.

The selected attempt appended once and repeated unchanged. The ledger
matched released record byte for byte. All 15 invalid cases failed at
both research boundaries without an append, including the previous success
after retry without Z3. All five additional tree controls failed guard.
The checksums, offline audit, strict Git verification and fresh replay
of lifecycle decisions passed.

The five-file Rust scope reproduced the existing 2,001 to 1,995 tokens
(−6, 0.30%) and 1,591 to 1,588 nodes (−3, 0.19%). New production delta
is zero. Separate scope receipts cover both five-file graphs, the Rust
verifier, 40 CLI Rust files and 11 Python files. Processes and Git require
the actual runs. Shell has no adapter. Research added 122 physical Rust
lines and 118 Python lines plus a patch adding 16 and removing 22 Python
lines. Shell scripts handle orchestration. Kiro 1.1.0 measured the three
new source files at +133 statements and +197 lines with zero errors or
warnings. It does not measure the patch or shell. The prior baseline had
631 errors and four parse failures among 727 selected files.

## Reproduction and limits

From the repository root set TRIAL to a new absolute path under
`~/.cache/lesscode` and run `bash docs/research/2026-12-14/sg40/run.sh`.
Use a second fresh path with [verify.sh](sg40/verify.sh) for archived
decisions. Replay fixes the ledger clock to the recorded date.
The [archive](sg40/receipts.tar.xz) retains SG39's internal folder name,
raw attempts, controls, Git bundle, manifests, hashes and measurements.
SHA-256 is `4d72fa7eda81396d74155203cd7190ee5428ce4d93c22a0e8ab5706a24df2cf9`.

The independent rebuild checks concrete outputs. The model interpreter
is shared, and native test and fault reports remain trusted. The new
challenge covers a consistent set of public records, not a compromised
invoker. The check still uses Python and a serial local selection.
Record and guard still run in Python. No installed workflow, new adapter,
platform transfer or approval follows from this result.
