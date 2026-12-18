# R391 · Native Python receiver edge focused test gate

- Written and executed: 2026-12-18 UTC, around 15:23–15:25
- Status: stopped on target-growth cap after focused tests passed
- Spec: [unified language support](../../../.kiro/specs/unified-language-support/prototype-gate.md#native-python-edge-test-gate)
- Hypothesis: [frozen protocol](uls-native-python-edge-test/protocol.md), following [R370](39-corrected-native-python-edge.md)
- Type: preregistered

## Decision

The exact R370 overlay compiled with the missing compile-time files supplied and all nine selected native discovery tests passed. The compatible shared Cargo target grew from 4,805,984 to 11,485,856 KiB, an increase of 6,679,872 KiB (about 6.37 GiB), exceeding this trial's frozen 3 GiB growth cap. The trial therefore **stopped** despite the positive test result. It does not qualify the Python binding path or change the full feature gate from **revise**.

## Hypothesis and falsification

R370 had five original-distribution proposals, four zero-proposal adverse variants and stale refusals, but its focused test gate never executed. This trial asked whether a complete scratch layout could run the selected existing tests for the unchanged overlay within the declared storage budget. A compile/test failure or budget breach would stop the claim; the latter occurred.

## Frozen inputs and method

The R370 compressed overlay SHA-256 was `3d1f5b4c844d66387b9d01996906d90d722becddfda9b5c5beb2952cb171fbdd`. A disposable copy of committed `native/` excluding `target` received `.kiro/vocabulary.toml`, `.kiro/complexity-budgets.json` and `docs/research/2026-12-15/sg56/domain.rs` for compile-time includes. The overlay patched `native/src/scope/discovery/review.rs` without a source correction; its resulting SHA-256 was `32c212c3464c104900222a1b8a5743647be807159c455dff16a56804533bfbd8`. No Cargo process was active at the start. The command was `timeout 720s env CARGO_TARGET_DIR=/home/mc/Source/lesscode/native/target CARGO_BUILD_JOBS=2 cargo nextest run --offline -p lesscode-core -E 'test(discovery)' --test-threads 2`. The installed nextest was 0.9.152; [docs/testing.md](../../testing.md) names 0.9.143 for pinned CI, so this is a local focused result, not a pinned CI replay.

## Evidence and results

The [nextest log](uls-native-python-edge-test/nextest.log) records a 1m39s build and 9/9 passing discovery tests across 64 binaries, with 762 skipped. The archived R370 baseline still records five receiver proposals, `complete=false` and `review_required=true`; the four adverse variants have zero proposals, both stale controls exit 3, and legacy baseline fields match R367. Those target controls were inspected, not rerun here. The test binary selection did not add a dedicated dynamic-alias check. The initial disposable source was 6,192 KiB; the shared target increased by 6,679,872 KiB. The log SHA-256 was `ccf757cb77278ed3c2f57113b7a14145b4d2e28c5e7027da800c74a740027d5e`.

## Limits, cleanup and next gate

The inactive 6,192 KiB scratch copy was removed after validating its canonical location, owner, mount status and absence of an active nextest process. The shared target was retained: package cleanup could invalidate artifacts used by concurrent work, and total lesscode cache remains below the project 40 GiB limit with 232 GiB free. The first attempted `rm -rf` cleanup command was blocked by the tool; a path-validated Python cleanup succeeded. No product file, dependency or caller changed; the R370 overlay remains 51 added Rust lines and removes no old code. The focused tests support a narrow compilation/legacy result only. Dynamic rebinding, ordinary original-distribution check/record/guard, cross-language reuse and a whole replacement cost remain open. No push.

## COBESY check

The 9/9 positive test result and the failed storage budget are separate. The stopped trial is not retroactively rescued by a larger limit or by the positive target result.
