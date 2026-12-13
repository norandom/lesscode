# Choosing an implementation agent

Proposed operating model for [solver-guided reduction](brief.md). Apply to
approved work only. This is a routing policy, not a production task list.
The owner retains phase approval and the foreground lead owns integration.
Use subagents only when explicitly authorized. The selected Codex agent
model is independent of Lesscode's configured endpoint. Running deterministic
checks requires neither an agent subscription nor a model key.

## Pick the model per change

Classify by the hardest decision in the change. A one-line change that could
accept a wrong edit belongs in the highest risk category. Split mechanical
work from semantic decisions when their interfaces are stable.

| Work and scope | Suggested Codex model | Reasoning | Evidence the agent hands back |
| --- | --- | --- | --- |
| Bounded edits with exact expected outputs, documentation links, fixture formatting, mechanical renames | gpt-6-luna | medium | Focused diff and expected versus actual output |
| Routine Rust code against a reviewed interface, CLI argument handling, receipt serialization, regression tests | gpt-6.2-sol | medium | Focused nextest result, relevant negative case and compatibility check |
| Platform integration, Windows process lifecycle, packaging, LibAFL observer wiring or deterministic corpus replay | gpt-6.2-sol | high | Platform log, repeatable replay and failure-path evidence |
| Novel extraction, cross-language semantics, symbolic state, solver fidelity, hybrid experiment design or acceptance policy | gpt-6.3-astra | high | Assumptions, concrete oracle, adverse controls and residual uncertainty |
| Unresolved semantic disagreement, possible false acceptance or independent review of a release-critical verdict | gpt-6.3-astra | xhigh | Minimal reproducer, disputed invariant, independent evidence and disposition |

These are initial routing choices. No model comparison has run. Check available
models at dispatch. If the requested model is unavailable, record the change
and use an equally capable route or keep the decision with the lead. Do not
silently downgrade verdict review. Compare review findings, retries, elapsed
time and available cost data across comparable work before revising defaults.

## Delegate and review

1. The lead supplies an approved requirement, baseline commit, observable
   behavior, permitted paths, forbidden changes, acceptance tests, resource
   limit and stop conditions. Record the model and effort with the assignment.
2. One implementer owns each writable path. Parallelize only independent
   scopes with frozen interfaces. The lead owns shared schemas, dependencies,
   integration order and commits. Keep one commit per completed task.
3. Return a diff, exact test commands, failure evidence, supported platforms
   and remaining gaps. Escalate immediately on a possible false acceptance,
   semantics conflict, unsupported platform assumption or change to a frozen
   contract. After two failed attempts on a routine issue, pass the reproducer
   to the next tier. Do not weaken the test to close the task.
4. A fresh reviewer checks the specification and diff against the real
   behavior. Use Sol high for routine changes and Astra high or xhigh for
   semantic or release decisions. Keep the scoring oracle independent of
   generator development. If delegation is unavailable, label review inline.
   A model switch alone does not establish independent review.
5. The lead reconciles results and checks the ordinary installed workflow.
   Preserve human approvals and the [prototype gate](prototype-gate.md).
   A green component check cannot close a missing end-to-end requirement.

## Windows is a first-class acceptance environment

Start with the existing Windows x64 MSVC release target. The current
[workflow](../../../.github/workflows/native-core.yml) runs a
[PowerShell test](../../../tests/windows-install.ps1) with Python blocked.
It stages a local core and disables model setup. It leaves the packaged
solver and hybrid workflow unverified. Windows ARM64 remains unqualified.

- **Installer owner, Sol high.** Exercise the packaged upgrade and fresh
  installation under Windows PowerShell 5.1 and PowerShell 7. Use a standard
  user, paths with spaces and non-ASCII names, preserved settings, a mock
  endpoint, and no Python, WSL, Cargo or separately installed AFL. Keep
  specimen build prerequisites separate. Check secrets stay out of logs.
- **Solver owner, Sol high for execution and Astra high for semantics.**
  Verify a pinned native [Z3 distribution](https://github.com/Z3Prover/z3/releases)
  with its needed runtime files. Check executable identity, paths, timeout
  and child cleanup, missing or corrupt solver, SAT with replay, bounded
  UNSAT and inconclusive results. Never accept a missing required check.
- **Feedback owner, Sol high for wiring and Astra high for interpretation.**
  Prototype a native Rust process runner with explicit per-input feedback.
  [LibAFL](https://github.com/AFLplusplus/LibAFL) supports Windows. Validate
  the chosen features, observer and scheduler on MSVC. Avoid a dependency
  on Unix fork servers. Compare identical saved inputs and observable results
  with Linux. Report unsupported observations and execution cost explicitly.
- **Independent reviewer, Astra xhigh for acceptance.** Require a Windows
  hosted run that rejects a faulty edit despite passing existing tests,
  replays the witness, accepts the correction within bounds, and refuses a
  stale receipt. Keep the Windows evidence separate from Linux Dagger results.

Use PowerShell for Windows commands. Local Windows builds and caches follow
the repository's D-drive storage policy. Do not require that drive on end-user
machines. No Windows solver or LibAFL result is claimed by this proposal.
