# Agentic SDLC and Spec-Driven Development

Kiro-style Spec-Driven Development on an agentic SDLC

## Developing Lesscode

Follow the Kiro workflow and the approved specification for implementation.
The Lesscode skills in `.agents/skills/` are product deliverables. Do not
invoke them as part of the repository development workflow.

## Running a requested Lesscode analysis

This section applies only when the user asks to use Lesscode to assess a
codebase, including an explicit self-application trial.

Start with `lesscode-discovery`. There is no default language. Before selecting a
target, survey the repository layout, nested manifests, build targets and entry
points. Do not stop at the first supported files. Distinguish product, tooling
and test roles from their callers and build evidence. Identify every component
and language involved in the requested behavior. Report support and gaps per
component. Decline an assessment if essential coverage is unavailable. Never
substitute a convenient target. Trace one observable responsibility through its callers,
helpers, state changes and tests before choosing files. Never batch independent
per-file scores into a reduction verdict. Supply related files of each language together to
`deconvolute measure-scope` and include them in the plan configuration. A file-only
run cannot see cross-file edges. Verify cross-language boundaries separately. Count moved code, new helpers and changed callers
in the comparison. Keep edits within authorization and disclose missing coverage.
See [agent setup and example](docs/agents.md).

## Project Memory
Project memory keeps persistent guidance (steering, specs notes, component docs) so Codex honors your standards each run. Treat it as the long-lived source of truth for patterns, conventions, and decisions.

- At each completed group, increment N and write `.kiro/task_N_handover.md` with the outcome, evidence, remaining gaps, current state and next eligible work. Use it as an internal checkpoint. The [decision rule](#when-to-involve-the-owner) supersedes older handover requests to pause or clear context between groups.

- Use `.kiro/steering/` for project-wide policies: architecture principles, naming schemes, security constraints, tech stack decisions, api standards, etc.
- Use local `AGENTS.md` files for feature or library context (e.g. `src/lib/payments/AGENTS.md`): describe domain assumptions, API contracts, or testing conventions specific to that folder. Codex auto-loads these when working in the matching path.
- Specs notes stay with each spec (under `.kiro/specs/`) to guide specification-level workflows.

## Project Context

### Research continuity

- For research-bearing design, task generation and implementation, load [.kiro/steering/prototype-first.md](.kiro/steering/prototype-first.md). A provisional design must pass a bounded real-code prototype gate before production task generation or execution; `-y` does not waive evidence. Prototype work itself is allowed before production tasks to avoid a bootstrap deadlock.

- Before continuing experimental work, read [docs/research/README.md](docs/research/README.md) and the latest applicable dated entry, then the linked Kiro spec.
- Record experiments, failed attempts and material hypothesis revisions under `docs/research/YYYY-MM-DD/NN-topic.md`, using [the entry template](docs/research/ENTRY-TEMPLATE.md) and COBESY's falsifiable framing.
- Update the research index and reciprocal spec links in the same change. Distinguish writing and execution dates; label retrospectives. Preserve evidence and earlier interpretations through dated amendments.
- Expand through evidence gates. Setup, extraction, model fidelity, behavioral checks, compression and adoption are distinct outcomes. Do not silently approve spec phases or weaken checks to obtain progress.

### Paths
- Steering: `.kiro/steering/`
- Specs: `.kiro/specs/`

### Storage gate for task groups

- Owner direction, 2026-11-17: keep disk use bounded. C: is off limits for build/cache relocation and storage cleanup; source-repository work remains in its existing location. On Windows, use D:\BuildArtifacts for generated outputs. On Linux, use ~/.cache/lesscode for disposable experiment copies (owner clarification, 2026-12-14). For Linux Rust builds, let Cargo use the configured target directory or its workspace default.
- Before a task group or a substantial build, measure free space on the filesystem holding the build outputs and measure lesscode-owned build caches. Default operating limits: at most 40 GiB of disposable lesscode build caches and at least 50 GiB free on that filesystem. These are storage limits, not changes to experimental time or evidence budgets.
- Reuse existing target directories by compatible toolchain/profile; do not create a new target directory per task or retry. Record any necessary isolated directory, its owner, purpose and cleanup point in the task handover.
- If either limit is crossed, do not start another heavy job. Inspect and clean inactive lesscode-owned caches first, then measure again. Do not interrupt an active job solely to clean its output. If safe cleanup cannot restore the limits, report the measured shortfall before proceeding.
- At task-group completion, remove disposable isolated build outputs and record retained paths, sizes and reasons. Preserve frozen binaries, experiment evidence and session history; count retained evidence separately and report its growth.
- Prefer tool-native cleanup. Resolve and validate each absolute cleanup target under the platform’s build-output location, establish lesscode ownership and check for active users before deletion. Never clean a shared target directory wholesale; use package-specific cleanup only when it cannot affect concurrent work.
- Other agents own non-lesscode caches. Do not prune their directories, shared Podman images/volumes or running containers as lesscode cleanup. Cleanup that requires their data or changing these limits needs a concrete owner decision.

### Steering vs Specification

**Steering** (`.kiro/steering/`) - Guide AI with project-wide rules and context
**Specs** (`.kiro/specs/`) - Formalize development process for individual features

### Active Specifications
- Check `.kiro/specs/` for active specifications
- Use `$kiro-spec-status [feature-name]` to check progress

## Development Guidelines
- Think in English, generate responses in English. All Markdown content written to project files (e.g., requirements.md, design.md, tasks.md, research.md, validation reports) MUST be written in the target language configured for this specification (see spec.json.language).

## Minimal Workflow
- Phase 0 (optional): `$kiro-steering`, `$kiro-steering-custom`
- Discovery: `$kiro-discovery "idea"` — determines action path, writes brief.md + roadmap.md for multi-spec projects
- Phase 1 (Specification):
  - Single spec: `$kiro-spec-quick {feature} [--auto]` or step by step:
    - `$kiro-spec-init "description"`
    - `$kiro-spec-requirements {feature}`
    - `$kiro-validate-gap {feature}` (optional: for existing codebase)
    - `$kiro-spec-design {feature} [-y]`
    - `$kiro-validate-design {feature}` (optional: design review)
    - `$kiro-spec-tasks {feature} [-y]`
  - Multi-spec: `$kiro-spec-batch` — creates all specs from roadmap.md in parallel by dependency wave
- Phase 2 (Implementation): `$kiro-impl {feature} [tasks] [--review required|inline|off]`
  - Without task numbers: autonomous mode (subagent per task + independent review + final validation)
  - With task numbers: manual mode (selected tasks in main context, still reviewer-gated before completion)
  - Owner default (2026-11-07): implementation runs in the foreground (manual mode with explicit task numbers); autonomous subagent-per-task mode only on explicit owner request
  - `--review off` skips task-local review; use it intentionally and keep `$kiro-validate-impl {feature}` as the final quality gate
  - `$kiro-validate-impl {feature}` (standalone re-validation)
- Progress check: `$kiro-spec-status {feature}` (use anytime)

## Kiro workflow and skills

Start in this checkout's `.kiro/` directory. Read the latest task handover,
the applicable steering and the approved feature spec. Use the feature's
`agent-routing.md` when present. Keep the workflow local to this checkout.

Before continuing, identify the feature, current phase, approved scope
and next permitted action from `spec.json` and the linked spec documents.
Reconcile any conflicting handover against those records and the owner's
instructions. A handover number, research entry or generic request to
continue cannot grant phase approval.

### When to involve the owner

**Owner direction, 2026-12-18. Review at architecture and task-group
level.** For a multi-component feature, prepare one whole-spec
architecture review that includes the existing baseline, proposed
interfaces, migration, dependencies, contradictions, release acceptance
matrix and all material choices with recommendations. Resolve routine
design details internally. Do not ask the owner to approve individual
research results, receipt fields, files, tests or implementation tasks.
Run bounded feasibility work and report its combined gate result in the
architecture package. For an additive multi-component feature, a
representative real-code prototype may support owner approval of the
whole architecture while later group gates remain explicitly blocked.
Record the demonstrated scope, unpassed gates and reapproval triggers.
Architecture approval never converts an unpassed group gate to `proceed`.

After design approval, prepare one `tasks.md` organized by outcome-level
parent groups with all child tasks, dependencies, criterion coverage,
verification and release checks visible together. Required Kiro task
approval is one review of that complete plan. A parent whose empirical
gate remains `revise`, `stop` or `not-run` is listed as blocked and
cannot execute production tasks; prototype work to clear that gate
remains eligible. Execute unlocked approved groups in the foreground
without per-task owner prompts. Group handovers and
research entries are internal evidence, not owner review requests.
Present a combined release decision only after qualification. If a
material choice or blocker genuinely needs the owner sooner, batch all
currently known choices in one architecture-level decision package and
keep independent work moving. Never infer phase approval from a request
to proceed or from the absence of objections.

**Owner direction, 2026-12-17. Steer by decision.** Carry the active
assignment or bundle through all eligible work in the authorized phase
in the same turn. Work in the foreground. In an active bundle, “proceed”
and “proceed with the group” resume the bundle. A named starting item
sets priority. Respect an explicit narrower request or stopping point.
After the owner answers a pending decision, apply the answer only to
that decision and resume the rest of the authorized assignment.

- Treat groups as internal milestones. After verification and handover,
  check dependencies and continue directly to the next eligible group.
  Give brief progress updates without requesting routine confirmation.
- Diagnose failures and retry within the applicable protocol and budget.
  Honor stop conditions immediately for the affected work. Preserve
  negative evidence and continue independent work within scope. Do not
  reset a budget or weaken a check to keep going.
- Involve the owner for a required Kiro approval, a material architecture,
  dependency or scope decision, or a blocker that needs owner input.
  Pause only the work that depends on the answer. Present the evidence,
  trade-offs and recommendation together. Continuing never grants approval.
- When context grows long, checkpoint the active assignment, verified
  results, unfinished work and next step. Resume from that state after
  compaction without asking the owner to clear context or repeat the
  assignment. Recheck the phase record and current checkout on resume.

### Before ending an execution turn

After each checkpoint and before a final response, check the **whole
assignment** against the spec and the owner's scope.

1. Identify what can advance now, including independent targets and
   work that can use evidence already collected. If anything is eligible,
   start it in this turn. A task, commit, test run, handover or local
   `revise` or `stop` result alone never ends the assignment.
2. If the owner could simply reply “proceed” and work could continue
   without new information or authority, continue immediately. Use a
   progress update for intermediate results. Do not ask for a routine
   decision or turn an internal design question into an approval.
3. End when the requested outcome or explicit stopping point is reached,
   or when no authorized work can advance. Give one combined report.
   If work remains, identify what prevents it, which alternatives were
   considered, and the precise decision or external change needed.
   Recommend a choice when the owner has one. Preserve all phase gates,
   trial limits and scope boundaries.

### Group verification

- During implementation, a group is one parent in the approved
  `tasks.md` and all its children. Check dependencies and select the
  explicit child IDs internally for foreground execution. Carry out
  each task, review, test, update its checkbox and commit it without
  asking the owner to advance individual tasks.
- During feasibility, a group is one bounded design decision and its
  related controls. Identify the open criteria and limits before
  execution. Record evidence and disposition in the gate. Keep
  research results separate from implementation progress.
- Verify the combined outcome against the group's criteria. Complete the
  storage checks, cleanup and [handover](#project-memory) for each group.

### Kiro tools

- Use the Kiro skills below when available. If a skill is missing, follow
  the local spec and retain its review and verification gates. Report the
  missing skill and the checks performed.
- Use `kiro-cli status <feature>` and `kiro-cli check --feature <feature>`
  for local progress and specification checks.
- Use `/skills` to inspect currently available skills
- Invoke a skill directly with `$kiro-<skill-name>`
- `kiro-review` — task-local adversarial review protocol used by reviewer subagents
- `kiro-debug` — root-cause-first debug protocol used by debugger subagents
- `kiro-verify-completion` — fresh-evidence gate before success or completion claims
- Use skills explicitly requested by the user and skills relevant to the task's domain, including design, accessibility, and UX.
- Select skills from their descriptions or metadata first, then read only the selected skills and the references needed for the task.
- Follow explicit host and project rules and retain required workflow checks. Do not skip relevant skills just because the task is small.

## Subagents

Owner rule, 2026-11-07: implementation tasks stay in the foreground (main
conversation context). Do not dispatch implementer, reviewer or debugger
subagents unless the user explicitly requests subagent execution; autonomous
subagent-per-task mode is not the default.

Current Codex releases enable subagents by default. Use the available tools when the user, project rules, or this skill's workflow calls for delegation; no experimental feature flag is required. An administrator or user can disable subagents by setting `enabled = false` under `[agents]` in Codex configuration.

Use a fresh context for each independent implementer or reviewer, passing the task-relevant inputs explicitly. If delegation is unavailable, follow the skill's inline fallback and identify the review as inline. Skill discovery alone does not prove subagent execution or independent review.

## Development Rules
- 3-phase approval workflow: Requirements → Design → Tasks → Implementation
- Human review required each phase; use `-y` only for intentional fast-track
- Keep steering current and verify alignment with `$kiro-spec-status`
- Follow the user's instructions precisely, and within that scope act autonomously: gather the necessary context and complete the requested work end-to-end in this run, asking questions only when essential information is missing or the instructions are critically ambiguous.
- Owner rules, 2026-11-07: (1) implementation tasks run in the foreground — no subagents unless the user states otherwise; (2) on Windows, run commands through PowerShell, never cmd.exe; (3) Rust tests run with cargo-nextest and Python tests with pytest-xdist, per [docs/testing.md](docs/testing.md); (4) one commit per completed task on main, and commit outstanding changes before starting an implementation run or the next task; (5) native CI and cross-platform verification run through the repository's existing Dagger configuration (`.dagger/`, `dagger.json`, `.github/workflows/native-core.yml` per [docs/ci-validation.md](docs/ci-validation.md)); locally, Dagger runs through the native Windows CLI against Podman and Linux-only runs use containers, preferably Docker Compose (owner update 2026-11-10, replacing WSL as the Dagger environment) — never execute development-task code in a WSL distribution.
- Owner rule, 2026-12-20, updating [R217](docs/research/2026-12-05/02-red-runners-and-release-2-3-0.md). Check `gh run list --workflow "Native core correctness"` for the pushed commit. For [documentation-only changes](docs/ci-validation.md#documentation-only-changes), require a green `Documentation links` job. The native jobs and step guard are intentionally skipped. Do not start a build or wait for native checks for that push.
- For code, workflow or mixed changes, require every hosted job to pass or record the red jobs and failing tests in the handover. A later documentation push cannot replace that evidence. Local Dagger covers Linux only. Qualify the exact release commit with the full native workflow before tagging.

## Steering Configuration
- For spec and implementation work, load the core steering files below from `.kiro/steering/`. Reuse current context rather than rereading unchanged files.
- Load additional steering only when required by project rules or relevant to the task.
- Default files: `product.md`, `tech.md`, `structure.md`
- Custom files are supported (managed via `$kiro-steering-custom`)
