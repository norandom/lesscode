# Onboard an existing repository with OpenIDEA Kiro

## Before changing code

1. Survey components and languages first. Record the repository root, current
   revision (`git rev-parse HEAD`), working changes and untracked files.
   For an existing change, identify the actual pre-change commit. A dirty
   working tree compared with HEAD includes earlier changes. Preserve them
   and distinguish them from this work.
2. Locate a trusted OpenIDEA executable. Check the project's pinned tool,
   `openidea-kiro-cli` and `kiro-cli` on PATH. Confirm the selected executable
   supports `code check`, `code config` and `code baseline` with `code --help`.
   Record its path and version. A different product also uses the name
   `kiro-cli`. Use the verified executable for every command below.
3. If missing, offer the [installer option](https://github.com/norandom/lesscode/blob/main/docs/agents.md#brownfield-onboarding).
   With installation authorized, use `LESSCODE_WITH_KIRO=only` with the updated
   Lesscode installer. Otherwise report the missing check. For v1.1.0,
   check for `.kiro/specs/`. An empty directory suffices. Create it only
   within authorized onboarding. For read-only assessment, leave the original
   unchanged and use an isolated copy or report the gap. No dummy spec is needed.
4. Run `kiro-cli code config` and `kiro-cli code check --all --show-highest`
   from the project root. Retain the report, configuration digest, limits,
   ignores and coverage. Identify which findings predate the change. Record
   the measured and missing components against the survey. Report exit 1 as
   findings and exit 2 as a failed check. Never claim a pass for skipped work.
5. Prefer a fixed Git revision. Only write or refresh a persistent baseline
   with explicit owner agreement. `kiro-cli code baseline` writes
   `.kiro/code-baseline.json` and can hide existing regressions if repeated.
   Without a usable revision or agreed baseline, report current measurements
   only. An onboarding-only request ends here.

## After an authorized change

Use the same tool version and rules. Run `kiro-cli code check --changed <base-sha>`
and read the full report including coverage. With a saved baseline instead,
use `kiro-cli code check --all`. Disclose rule or scope changes. Include
untracked additions explicitly with `--files` or `--all` until tracked.
`--summary` shortens the output. `--local` omits cross-file checks.

Report the before and after values for affected routines, new and worsened
breaches, improvements, existing debt, net statements and lines, and anything
unmeasured. Keep these separate from Lesscode's behavior checks, mutation
results and whole-replacement accounting. A metrics pass cannot prove behavior.
Report blockers before recommending adoption. Do not waive a finding or
refresh the baseline to clear it.

OpenIDEA Kiro 1.1.0 measures Rust, Python, TypeScript and JavaScript. Reconcile
coverage with the project inventory, including Java and other unsupported
languages. Missing metrics on a required component limit the conclusion.
