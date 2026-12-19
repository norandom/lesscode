# R418 · All five callers observed the write before denial

- Written 2026-12-19 at 10:08 CET. Execution 10:02:46–10:08:41 CET.
- Completed, preregistered [H-ULS-348](uls-direct-effects/protocol.md)
  at 7d7beb9b, after [R417](02-equal-error-comparison.md).
- [Group B](../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
  for 2.2–2.3 and requirements 4.2–4.7, 5.1–5.4 and 9.6–9.7.

## Decision and falsification

Proceed with native derivation and comparison for the demonstrated
closed observation contract. The five 2.1 calls retained both namesakes,
selected the provider, ran the actual test and distinguished the write
and later read despite the same denial. An accepted stale or malformed
record, wrong target or missed difference would defeat this result.
This is the authored minimum control. The original project limitations
in R417 remain. An alternate static import and a missing resolution
record alone cannot qualify actual runtime ambiguity for 2.3.

## Method and replay

Verify the [kit digests](uls-direct-effects/SHA256SUMS).
The [fixtures](uls-direct-effects/fixtures.py) are repository-authored
controls, one direct operation per language. Use the fe3869d6 Linux
executable identified by setup.sha256 in the [archive](uls-direct-effects/results.tar.xz).
Set v to an empty scratch directory under ~/.cache/lesscode and export it.
[Setup](uls-direct-effects/setup.sh) reads the local evaluator in
uls-binding-347-evidence. For a fresh build supply that executable there.
Use the repo root, R300's locked TypeScript distribution and the image
identities in evidence/images.

```sh
kit=docs/research/2026-12-19/uls-direct-effects
bash "$kit/setup.sh"
python3 -B "$kit/execute.py" base equal omit alternate repeat
python3 -B "$kit/records.py" > "$v/records.json"
```

[The runner](uls-direct-effects/execute.py) checks role, call, alternative,
selection, source paths, loaded identity and digests before and after each
test. Each arm uses a distinct directory and process. The test container
has read-only project source and separate writable output. Rust runs
rustc --test on the project and reports the test executable and provider
type. Java reports class resources and JVM class loading. Python uses
pytest-xdist worker and module paths. Node uses entry and module URLs.
The TS project type-checks in bundler mode. A separate compilation erases
types and rewrites the literal extension before Node runs the output.
Trust the reviewed tools and observers in this isolated control.
Paths and file hashes do not independently attest arbitrary loader bytes.

[Assembly](uls-direct-effects/records.py) checks fixture digests against
the artifact inventories, uses the observed test invocation as an
identity and locates events at the reviewed logging sites. These plans
are assembled from a trusted run. They cannot establish independently
selected publication authority. To reproduce the native controls place
the archived effects.rs under native/src/adapters and effect_replay.rs
under native/src/step of 7d7beb9b in disposable storage. Register both in
their respective mod.rs files, put records.json at
native/adapters/fixtures/direct-effects.json and run locked cargo-nextest
with the filter `test(effect_replay)`. The kit retains the trial code
independently of subsequent production review.

## Results and limitations

One initial Python discovery refused the observer's with statement.
The harness incorrectly indexed its absent static target. Preserved
the refusal and initial scripts. Replaced only the logger's resource
management with try/finally, checked for an absent selection and ran
that baseline before proceeding. Rustfmt was missing in the initial
Rust image. Added it and Clippy to the disposable build container.
No project test or behavioral failure was retried.

Across 26 discovery calls and 25 actual tests, all five references,
second references and equivalents reported the attempted write from
0 to 1 before denial and the subsequent read of 1. Both the omission
and the alternate gave the same denial and a read of 0 on each target.
The JS and TS controls also distinguished property absence, undefined
and null before the operation and read the state after an await.
All three native replay tests passed on those records, including event
deletion, adjacent swaps, entry, changed artifact and unresolved-selection
controls. No solver or additional product dependency. The fixture and
harness add 347 lines, the disposable native module and tests 463.
Trial scratch measured 128,852 KiB for project cases, below 640,000 KiB
including the shared build at the native check. The archive adds 45,000
bytes. No compression, general effect inference or release claim.

The supported path uses one logical object, integer state, one synchronous
operation, a denial message and a later read. Arbitrary object graphs,
concurrency, exception type identity, dynamically selected providers,
unobserved writes, new tools and unsupported event shapes need separate
evidence. Preserve the controls when integrating the production adapter.
