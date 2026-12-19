# Lesscode skills and command index

First survey the repository, including nested projects, build targets and entry
points. Identify the languages that implement **one behavior**. Keep following
calls across boundaries even after finding files a tool can analyze. Disclose
partial coverage and decline a verdict that requires unavailable evidence.

For example, ask the agent to trace how checkout applies a discount.
A skill guides the agent through a decision. A terminal command produces evidence you can inspect.
[Install the skills globally or in one project](agents.md) and open a fresh session.

| Phase | Question | Where to go |
| --- | --- | --- |
| 1. Discover | Which callers, helpers, writes and tests belong together? | [Skills S1–S5](#skills) and [D1–D3](#discovery-and-measurement) |
| 2. Plan | Which faults can the current tests miss? | [T1](#checked-steps) and [D4–D7](#discovery-and-measurement) |
| 3. Protect | Can we make a test fail on each relevant fault before editing production code? | [T2–T5](#checked-steps) |
| 4. Change and check | Does one declared change preserve behavior and reduce the agreed cost? | [T4](#checked-steps), [D8–D9](#discovery-and-measurement) and optional [A1–A7](#contracts-and-evidence) |
| 5. Record and review | Which exact change passed, and what remains uncertain? | [T6–T10](#checked-steps) and optional [H1–H4](#git-hooks) |
| Optional model work | Do we need generated candidates or endpoint checks? | [R1–R3 and M1–M5](#generation-and-models) |

The IDs are lookup keys. Most changes use only a few rows. Stop after phase 1 for an investigation.
For a normal edit, review the scope, plan, add missing tests, declare one step, change the code,
check it and record the result. A failed check sends you back to the change or the tests.

## How one skill leads to the next

Start with the behavior and say how far you want to go. You can also start
directly with any skill below. The agent should use the evidence you already
have and explain the next action. You do not need to memorize a sequence.

> Trace checkout discounts. Tell me what you found and which step you recommend.
> Stop before editing.

For example, the agent might find two discount calculations and no test for
an expired coupon. It should recommend testing expiry first and stop. To continue,
say “Add the missing test only” or “Check the expiry case, then simplify the
duplicate calculation within the agreed scope.”

- **One missed case** can often be pinned inside a checked refactor.
- **Several under-tested functions** may need a tests-only branch. After a successful
  protection result and the owner's merge, resume the original change on the merged base.
- **Conflicting state** calls for a before-and-after table of writable and tested states.
  **Mixed decisions and I/O** call for checking the decision separately from the effects.
- **A failed or incomplete check** should lead to an explanation and a specific repair.
  The agent must leave required approvals and merges to the owner.

These are agent instructions. The CLI runs individual commands. If your client cannot
load the next skill automatically, invoke the recommended skill by name and pass along
the behavior, revision, files, tests, results and unresolved question.

## Skills

Use the name in a prompt, for example `$lesscode-discovery Trace checkout discounts. Stop before editing.`
in Codex or `/lesscode-discovery Trace checkout discounts. Stop before editing.` in Claude Code.
The links open the full instructions.

| ID | Skill | When to use it | Phases and handoff |
| --- | --- | --- | --- |
| S1 | [lesscode-discovery](../.agents/skills/lesscode-discovery/SKILL.md) | Find the smallest complete behavior worth changing. | Survey the repository, check support, trace the behavior, separate common rules from differences, check existing APIs, propose a replacement and agree on how to test and measure it. Pass reviewed files to D2 and T1. |
| S2 | [deconvolute](../.agents/skills/deconvolute/SKILL.md) | Decisions are mixed with I/O or state changes. | Map the scope, separate decisions from effects, inspect writes and gaps, compare bounded cases, test faults and measure size. Use S3 to check the change. |
| S3 | [refactor-in-steps](../.agents/skills/refactor-in-steps/SKILL.md) | Make one small, reviewable edit. | Plan, declare the step, pin faults, edit, judge, then record and guard. Use S4 first when several functions lack protection. |
| S4 | [protect-before-reduce](../.agents/skills/protect-before-reduce/SKILL.md) | Tests miss faults in the functions you want to change. | Select functions from T1, begin a tests-only stage, add and pin tests, check and read the protection result. Return to S3 after reviewing remaining gaps. |
| S5 | [untangle-state](../.agents/skills/untangle-state/SKILL.md) | Flags and state transitions are scattered. | Plan, inventory writable states, compare reachable and tested states, add tests, declare and rework, check and record, then tabulate before and after. Use S2 if effects block tests. |

S5 also describes four Rust research tools from the [state experiments](experiments/state-consolidation/e5-bound/Cargo.toml).
`state-holders` inventories storage, `walk-gen` generates method sequences for one type,
`scope-walk` generates walks across a subsystem and `scope-watch` observes test execution.
Build those separately if needed. The released CLI does not include them.

## Discovery and measurement

These tables cover [Lesscode 3.0.0](releases/3.0.0.md). Release 2.5.1 supports only the Python form of discovery. Prefix each core command with `lesscode-core`.
Use `lesscode-core --version` to check the binary and append `--help` to any core command or group
for arguments. For example, `lesscode-core help step protect` lists the two protection commands.

| ID | Core command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| D0 | `deconvolute inventory` | 1 | Survey nested manifests, source roles, languages, exclusions and support. Keep the snapshot for review. |
| D1 | `deconvolute discover` | 1 | Use `--reviewed` for all five languages. Supply [the original test call](driver.md#start-from-a-reviewed-test-call) to check a direct receiver. Review alternatives and missing files before D2. The legacy form reads up to 100 Python files. |
| D2 | `deconvolute measure-scope` | 1, 4 | Counts functions and calls across the supplied files together. Include the same scope in T1 and account for changed callers and moved helpers when comparing. |
| D3 | `deconvolute analyze` | 1 | Lists one file's functions, mutation sites, state writes and gaps. Inspect writes against an optional frame specification and use D2 for cross-file calls. |
| D4 | `deconvolute admit-pack` | 2 | Checks a language pack before relying on its mutation rules in D5 or D7. |
| D5 | `deconvolute mutate` | 2 | Writes variants with planted faults for inspection. D7 runs tests against faults. |
| D6 | `deconvolute merge-annotations` | 2 | Keeps sites selected by enough annotation lists. Supply the output to D7 with `--annotations`. |
| D7 | `deconvolute run` | 2, 4 | Runs project tests on mutated copies. Investigate unnoticed faults or use T1 for a per-function plan. |
| D8 | `deconvolute bound-check` | 4 | Compares modeled expressions with a solver and runs the target's commands over stated cases. Report the bounds with the result. |
| D9 | `deconvolute density` | 4 | Checks mechanical reduction thresholds between baseline and candidate. Review behavior and whole-scope costs separately. |

For a project with these files, start at its root and review the first result before running the second command.

```sh
lesscode-core deconvolute discover --lang python --root . --source-root src --test-root tests --file src/pricing.py --function apply_discount
lesscode-core deconvolute measure-scope --lang python --root . --file src/checkout.py --file src/pricing.py
```

If checkout also calls a rounding helper, include its file in the measurement and plan.
A test reference alone cannot show whether a wrong discount would fail a test.
See the [two-file walkthrough](agents.md#why-the-files-belong-together) and [fault testing guide](driver.md).

## Checked steps

Use the [step guide](steps.md) for configuration, declarations, work directories and exit codes.
T1, T3, T4 and D7 execute project commands in copies. Review the commands and external effects first.

| ID | Core command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| T1 | `step plan` | 2 | Runs fault tests and lists missed faults by function. Choose a change or use T2 for a protection stage. |
| T2 | `step protect begin` | 3 | Checks the plan against current code and writes the stage declaration and tasks. Add tests before changing production code. |
| T3 | `step pin` | 3 | Checks that a test passes on unchanged code and fails on a named fault. Repeat for relevant faults before T4. |
| T4 | `step check` | 3, 4 | Compares tests and planted faults on the base and declared step. Read the verdict before T5 or T6. |
| T5 | `step protect result` | 3 | Reads T4's verdict for the selected functions and writes a protection report. Address gaps before starting the reduction. |
| T6 | `step record` | 5 | Adds an accepted step, explicit override with reason, or release to the ledger. An override leaves the failed check visible. |
| T7 | `step guard` | 5 | Checks that a step branch has a verdict matching its exact content. Recheck changed content with T4. |
| T8 | `step reports` | 5 | Writes an index page linking several individual reports for review. |
| T9 | `step set` | 5 | Collects several refactorings into one data file and viewing page for joint review or T10. |
| T10 | `step set-pdf` | 5 | Uses a locally installed browser to render a set as a shareable PDF. |

## Contracts and evidence

These checks support a separate baseline and candidate comparison. Use fresh output paths outside the source trees.

| ID | Core command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| A1 | `prepare` | 2 | Freezes the baseline and reviewed manifest in an external JSON file for A2. |
| A2 | `compare` | 4 | Compares supplied roots and evidence against the frozen baseline. Review `result.json` and `report.md`. |
| A3 | `admission` | 5 | Checks artifact bytes against sidecar digests and writes a receipt. Review what the verified artifacts actually demonstrate. |
| A4 | `budgets` | 4, 5 | Checks configured size ceilings and writes a receipt. H2 and H4 apply budget checks before a push. |
| A5 | `surface derive` | 2 | Captures public declarations in the selected files for later comparison with A7. |
| A6 | `surface check-syntax` | 4 | Performs a line-based syntax check of candidate files. Follow with A7 and project tests. |
| A7 | `surface verify` | 4 | Checks the candidate against the public surface captured by A5. Test behavior separately. |

## Optional OpenIDEA Kiro commands

For [brownfield onboarding](agents.md#brownfield-onboarding), use the separate
OpenIDEA executable. These commands do not call a model.

| ID | Command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| K1 | `kiro-cli code config` | 1 | Record limits, ignores and configuration digest before comparing. |
| K2 | `kiro-cli code check` | 1, 4 | Start with `--all --show-highest`, then use `--changed BASE_SHA` to review tracked changes. Compare coverage with S1. |
| K3 | `kiro-cli code baseline` | 1 | Writes a persistent reference. Use only after owner agreement when a revision is unsuitable. |
| K4 | `kiro-cli check` | 5 | Audits specs. H4 can call it with `--feature` if installed in the project's `tools/bin`. |

## Git hooks

Choose one hook for a repository. The install commands write a Git hook. Installing skills leaves hooks alone.

| ID | Core command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| H1 | `deconvolute install-hook` | 5 | Installs the budget-only pre-push hook that calls H2. |
| H2 | `deconvolute pre-push` | 5 | Enforces complexity budgets on push. Use H3 when step verdicts must also be checked. |
| H3 | `step install-hook` | 5 | Installs the combined pre-push hook that calls H4. |
| H4 | `step pre-push` | 5 | Runs budgets, the step guard and specification audit. Resolve failures before retrying the push. |

## Generation and models

These are optional. Before preparing a model-assisted change, run
`lesscode-setup.ps1 -Status` on Windows or `lesscode-setup.py --status` on Linux and macOS to check local settings
without sending data. If blocked, [configure the endpoint](model-endpoint.md#guided-setup)
and verify its response with M1 before relying on R2.
Check what code and data the endpoint will receive. Use `lesscode-model --version` to check the separate binary.

| ID | Core command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| R1 | `regenerate prompt` | 2 | Builds and hashes a prompt for review before a model call. |
| R2 | `regenerate run` | 4 | Runs a single recorded generation turn through the model binary, writes the candidate and records a receipt. Review and test the output. |
| R3 | `regenerate refine` | 4 | Reserved entry for experimental multi-turn refinement. The released CLI exposes no runnable refinement workflow. Use R2 for a single turn. |

| ID | Model command | Phase | What it does and what follows |
| --- | --- | --- | --- |
| M1 | `lesscode-model check` | 2 | Sends a small fixed task to check endpoint usability before M2 or M3. |
| M2 | `lesscode-model call` | 4 | Reads one JSON request from standard input and writes a JSON answer. R2 handles the surrounding generation turn. |
| M3 | `lesscode-model measure` | 2 | Runs a task set and evaluates direct answers and repair attempts. Review suitability before adoption. |
| M4 | `lesscode-model guard adopt` | 2 | Records reference performance, variation and tolerances for a named endpoint measurement. Keep the reference for M5. |
| M5 | `lesscode-model guard check` | 5 | Compares endpoint performance with the adopted reference. Investigate regressions before relying on new results. |
