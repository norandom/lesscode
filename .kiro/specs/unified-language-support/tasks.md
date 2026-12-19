# Unified language support · implementation plan

**Plan approved at `85261a25` · 2026-12-18.** The owner approved the
[five-language architecture](release-closure.md#architecture-review-package--current-decision)
at `6d79c174`. This plan covers all [44 criteria](requirements.md).
Group A passed [structural verification](verification/group-a.md) after the owner approved the pinned grammar.
Group B passed [bounded binding and observation verification](verification/group-b.md). [Group C](verification/group-c.md) passed for the reviewed runner and publication contracts. [Group D](verification/group-d.md) verified the reviewed crossing,
migration and toolchain isolation. All 15 tasks passed. The owner approved [v3.0.0](https://github.com/norandom/lesscode/releases/tag/v3.0.0), published from 827a1b28.

[Qualification attempt](verification/group-d.md#original-projects) ·
[Approved corrective group](qualification-amendment.md) · 2026-12-19

At 4d475121 all six [hosted jobs](https://github.com/norandom/lesscode/actions/runs/50509594641)
passed. Four original graphs had no resolved calls and one project
refused discovery. The two verified repairs cover selected inputs.
The owner approved R as a single group before the remaining D exit.
[R429](../../../docs/research/2026-12-19/14-original-scope.md) closed the
standalone experiment. [R430](../../../docs/research/2026-12-19/15-integrated-route.md)
matched five original scopes. [R431](../../../docs/research/2026-12-19/16-worker-proof.md)
brings protected prototype replays to four of five. Python, JavaScript,
Rust and TypeScript passed. [R432](../../../docs/research/2026-12-19/17-java-prediction.md)
completed Java under the [approved correction](worker-oracle-decision.md).
[Production R](verification/group-r.md) completed all five protected
histories. [4.3](verification/release/README.md) qualified the installed candidate at 827a1b28.

## Decision and dependencies

| Group | Entry evidence required in addition to plan approval | Outcome to verify together |
| --- | --- | --- |
| 1 · A · Complete | Independent JavaScript admission, mixed component selection, legacy and platform controls | All five languages use the same reviewed scope across ordinary structural commands. |
| 2 · B · Complete | A complete and a shared producer demonstrated on distinct original projects with adverse binding controls | Each adapter identifies the actual caller and test, preserves observable state and explains uncertainty. |
| 3 · C · Complete | B complete and fresh original Python and JavaScript checks demonstrate partial refusal, protected repair and complete publication | Only complete current evidence can support acceptance and publication. |
| 4 · D · Complete | A–C complete and the integrated candidate passes the real crossing, five installed paths, migration, SG56 and hosted controls | Verify the release revision, published support matrix and total cost together. |
| 5 · R · Complete | 4.1 and 4.2 verified. Real-project gate for each mechanism and its dependencies required. | Rejoin the original caller, reviewed scope and published history in all five projects before 4.3. |

Use the [phase record](spec.json) and [parent gates](prototype-gate.md#production-group-gates)
before starting any child. A parent needs its own recorded `proceed` for the
mechanism in use. Prototype work and independent migration checks may run
before production. Preserve failed trials and their limits. An approved
plan alone leaves every unpassed group blocked.

Each original A–D child corresponds to the [existing evidence map](remaining-work.md#remaining-evidence)
in order (1.1 owns A.1 through 4.3 owning D.3). Within each parent work in
number order. Apply the [design file plan](design.md#file-structure-plan)
and the checks below to every child. Retain one reviewed scope across
the entire workflow for Python, TypeScript, JavaScript, Java and Rust.

## Tasks

- [x] 1. A · Select the complete reviewed scope · COMPLETE
  - [x] 1.1 Inventory components and report capabilities before selection
    - Start with the existing budget checker. Verify a missing inventory entry and an over-limit file fail. Reconcile the inventories and capture the four shipped packs, CLI aliases and Python discovery outputs for comparison.
    - In discovery, the registry and CLI, enumerate nested packages, builds, entry points, generated copies, references and overlapping source, test and tooling roles. Bind paths, bytes, ancestor configuration, limits and exclusions to a stable snapshot.
    - Verify the same parent CommonJS conflict under a narrowed root, a changed manifest, a Rust file with embedded tests and unavailable tooling. Report supported, partial, unsupported or unverified per operation with locations, versions and fallback checks. Reject conflicting selections without a default language.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Selection, Discovery_
    - _Requirements: 1.1, 1.2, 1.3, 1.4_
  - [x] 1.2 Admit JavaScript independently and preserve the four existing drivers
    - Apply the reviewed dependency decision in the native manifest and lock, register the JavaScript pack and route CLI selection through the compiled grammar and pack identities. Keep syntax rules in packs and preserve stored names.
    - Check distinct JS and TS identities on identical bytes, package mode, extensionless launchers, default and side-effect imports with zero sites, malformed input, missing grammar, TS type export and conflicting dialects. A missing dependency edge must produce a located gap.
    - Require independent admission and parity tests, including exact pack membership, model fixtures and unchanged legacy diagnostics. Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Selection_
    - _Requirements: 2.1, 2.2, 2.4_
  - [x] 1.3 Use one snapshot for discovery, analysis, measurement, planning and mutation
    - Extend the discovery index, imports, edges and review output. Traverse callers, callees, exports, reads, writes and direct and indirect test leads without executing project code. Show competing seeds with spans, traversal order and truncation. Preserve Python v1 and its 100-file limit.
    - Compare related files together per language. Recheck the snapshot, actual functions and selected sites at plan and execution. Preserve omitted versus empty focus lists. Cover branches, writes, failures, ordering decisions and call arguments.
    - Verify deterministic repeated output, line disambiguation, no hook execution, refusal on changed inputs, parseable mutations and separate detected, survived, invalid, timed out and unexecuted outcomes with operator, span, digest and test evidence.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Discovery, Selection, Workflow_
    - _Requirements: 2.3, 2.5, 3.1, 3.2, 3.3, 3.4_

- [x] 2. B · Resolve calls and observe effects · COMPLETE
  - [x] 2.1 Trace the selected use through its actual caller and test
    - In the shared binding records and five adapter resolvers, retain the use, declaration, alternatives, receiver, configuration and reasons for each exclusion. Keep name counts, resolved definitions and observed calls separate.
    - Verify a direct cross-file call with a same-named alternative and the relevant test in each language. Reverse declaration order, change a receiver and shadow an observer helper. Require the justified choice or a located gap.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Resolution_
    - _Requirements: 4.1_
  - [x] 2.2 Derive and compare independent ordered observations
    - In the adapters, effects records and replay, bind each arm to its own sources, build configuration, tools, actual test entry, loaded artifacts and assumptions. Record inputs, prior state, guards, calls, conditional writes, values, errors and termination. Compare logical aliases and required order.
    - Exercise Python imports, rebinding, truth, mutable aliases and exceptions, TS type erasure and emitted modules, JS receivers, coercion, missing properties, undefined, null and async order, Java overloads, virtual dispatch, exceptions and object updates, and Rust modules, features, traits, references, bounds, early returns and panics. Locate every unsupported operation.
    - On each target use 2.1's call and test to distinguish a pre-error write and later read from an equal error without the write. Verify substituted build output, changed test bytes and reordered events cannot support agreement.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Resolution, Observation_
    - _Requirements: 4.3, 4.4, 4.5, 4.6, 4.7, 5.1, 5.2, 5.4, 9.6_
  - [x] 2.3 Withhold conclusions that depend on unresolved effects
    - Propagate gaps from each adapter to dependent observations with source locations and alternatives. Retain a confirmed difference and unrelated valid results even when another check is incomplete.
    - For each target demonstrate two feasible providers with divergent public outcomes while observing just one. Require both alternatives and refusal of a complete verdict. Remove an event or its ordering evidence and check that no default replaces it.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Resolution, Observation_
    - _Requirements: 4.2, 5.3, 9.7_

- [x] 3. C · Refuse, repair and publish · COMPLETE
  - [x] 3.1 Run isolated checks against an independent oracle
    - In declarations, component planning, obligations and check, reconstruct required checks from active review. Select a fresh attempt before fallible work. Execute both revisions in isolated copies with the same recorded inputs, declared project tests, applicable mutations and independent concrete reference.
    - Check actual worker and test entry, loaded artifacts and effects. Verify repeated clean results, equivalent changes, missing outputs, timeouts, altered tool identities and an interrupted retry. Keep an inspectable partial check with open obligations and preserve any confirmed difference.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Workflow, Observation_
    - _Requirements: 6.1, 6.3_
  - [x] 3.2 Protect the original behavior and verify the repair
    - In protection, repair handoff and obligation checks, refuse a public difference missed by the original suite. Save the input, prior state, ordered witness and first difference. Require a regression that passes the original and fails the fault. Replan after test changes and bind the fresh repair to that refusal and original reference.
    - Demonstrate the sequence on each target, including an intervening failure and a mismatched predecessor. Preserve SG56 model coverage, tool identity, replay and bounded UNSAT requirements. Replay SAT witnesses and withhold acceptance on unknown or disagreement. With no applicable model, report only observed bounds and gaps.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Workflow, Observation_
    - _Requirements: 6.2, 6.4, 6.5_
  - [x] 3.3 Bind ordinary check, record and committed guard to the selected attempt
    - Integrate the compact versioned invocation with attempt selection, manifest, verdict and both readers. Define canonical bytes and digest vectors. Verify plan, scope, pack, grammar, adapter, revisions, build and test inputs, load and ordered effect references, obligations and decision against the selected run.
    - Exercise the ordinary workflow from discovery through committed guard without per-edit scripts or a user model. Verify idempotent record and committed validation without project execution. Replay in a fresh checkout without copying private state. Require refusal when selection is unavailable.
    - Test two runs on one commit, interrupted selection, stale source, missing events, mixed attempts, unknown versions and false completion after outer hashes are recomputed. Reach the partial-status check with otherwise valid evidence. Both readers must refuse and leave the ledger unchanged. Restore complete evidence and verify acceptance.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Workflow, Publication_
    - _Requirements: 8.1, 8.2_

- [x] 4. D · Integrate, migrate and qualify · COMPLETE
  - [x] 4.1 Verify the real JavaScript to TypeScript crossing
    - Connect the component plan, observation and verdict for the real launcher and emitted handler. Bind both endpoints, transformations, callers and direction to the reviewed revision. Retain the component outcomes alongside the integrated check.
    - Show isolated passes with a boundary fault. Compare requests, responses, order, errors and state, including compensating changes with equal final output. Require a difference at the interface and withhold the joint verdict for a missing or stale endpoint.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Workflow, Observation, Qualification_
    - _Requirements: 7.1, 7.2, 7.3, 9.3_
  - [x] 4.2 Verify migration, runtime isolation and published guidance
    - In version dispatch, CLI and report consumers, preserve earlier configuration, discovery and receipt meanings or require explicit migration and recheck. Keep historical name counts separate from resolved calls. Compare all four legacy paths, the archived 30 publication histories and installed SG56 controls including all 20 publication refusals.
    - Run structural operations without project runtimes or a model service. Remove one toolchain at a time and verify only dependent execution is blocked. Reconcile results with the README matrix, driver, steps, agent guides and installed skills. Record changed dependencies and any regressions.
    - Pass the whole-file caps and retain the [budget receipt](#verification-for-every-group).
    - _Boundary: Selection, Publication, Qualification_
    - _Requirements: 8.3, 8.4, 8.5, 9.4_
  - [x] 4.3 Qualify the exact release revision and publish the evidence for review
    - Own installed integration tests, CI evidence and the [release matrix](release-closure.md#one-release-acceptance-matrix). For each language run a real multi-file responsibility with its own oracle through all ordinary commands. Require unchanged and equivalent passes, a missed fault and distinguishing input, protected repair, ambiguity and stale refusal. Repeat the 2.2 and 2.3 minimum controls and 4.1 crossing.
    - Audit shared modules and compare baseline and candidate totals and deltas for maintained code, helpers, callers, adapters, tests, configuration, tooling, dependencies, manual work and raw and published evidence. Report behavioral limits separately from cost and platform coverage.
    - Test and evidence files are outside production caps. Recheck all maintained files with the budget command below. Require the existing Dagger pipeline and green hosted Native core correctness jobs on the release revision for Linux, macOS and Windows. Record missing or red jobs and failing tests. Keep release open until every required row passes and present one release decision.
    - _Boundary: Qualification_
    - _Requirements: 9.1, 9.2, 9.5_

- [x] 5. R · Qualify the original responsibilities · COMPLETE
  - [x] 5.1 R.1 · Recover a reviewable scope
    - Follow the original caller, helpers, state, tests, configuration and competing definitions on the five unchanged inventories. Preserve the full build context. Verify omitted files, changed manifests and ambiguous providers block dependent claims. Require discovery, measurement and plan to select identical sources.
    - _Boundary: Discovery, Selection, Resolution_
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 2.5, 3.1, 3.2, 3.3, 3.4, 4.1_
  - [x] 5.2 R.2 · Bind observations to the original callers after 5.1
    - Demonstrate the correct cross-file selection, alternate dispatch, original test and loaded artifact. Exercise pre-error writes, later reads, missing events and substituted artifacts on each path. Keep unresolved effects open.
    - _Boundary: Resolution, Observation_
    - _Requirements: 4.2, 4.3, 4.4, 4.5, 4.6, 4.7, 5.1, 5.2, 5.3, 5.4, 9.6, 9.7_
  - [x] 5.3 R.3 · Publish original histories after 5.1 and 5.2
    - On each complete reviewed selection require unchanged and equivalent passes, an upstream-missed fault with independent distinguishing input, protection, repair, record, guard and fresh replay. Use the existing Git pin and partial policy.
    - _Boundary: Workflow, Publication, Qualification_
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5, 8.1, 8.2, 9.1, 9.2_

R rechecks existing criteria without transferring their ownership.
Use the [approved limits](qualification-amendment.md#plan-integration-and-limits)
and whole-file checks below for each child. After R repeat 4.1 and
4.2 together with 4.3 on the exact candidate.

## Verification for every group

Follow [complexity steering](../../steering/complexity.md#required-in-tasks).
Register new files and responsibilities in the native budget configuration,
Kiro inventory and breadth map. Check entire maintained files against the
400 physical line, 300 syntax unit and 80 line function caps and existing
ceilings. Use the current built binary from the repository root, save a
fresh receipt per child and stop on missing scope or a breach.

```sh
lesscode-core budgets --config native/complexity-budgets.json --root native/src --out "$HOME/.cache/lesscode/uls-budgets.json"
```

Archive each receipt with its task before reusing the output path.
Run [targeted tests](../../../docs/testing.md) with cargo-nextest and
pytest-xdist where applicable, plus separate doctests and the affected
[CI checks](../../../docs/ci-validation.md). Review each change inline,
verify adverse controls and commit each completed child on main with
its checkbox. Verify all children together against the parent outcome,
check storage and cleanup, then record the evidence and gaps in one
handover. Continue across eligible groups in the foreground. Preserve
the [architecture review boundaries](release-closure.md#owner-review-contract)
and keep release authorization separate.
