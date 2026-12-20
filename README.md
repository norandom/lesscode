# Lesscode

[![DOI](https://zenodo.org/badge/1440672292.svg)](https://doi.org/10.5281/zenodo.23958363)
[![Release](https://img.shields.io/github/v/release/norandom/lesscode)](https://github.com/norandom/lesscode/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

![Before: a tired developer eats a plate of spaghetti labelled with nested loops and conditions. After lesscode: the same developer, cheerful, with a bowl of vegetables labelled with single statements.](docs/images/before-after-lesscode.png)

Lesscode helps a coding agent simplify one behavior at a time. It traces
the code involved, plants faults in disposable copies to find gaps in your
tests, and measures how much code a proposed rewrite actually removes.
You choose what to change. The agent can write the edit and run the checks.

[Install](#install) · [First agent prompt](#try-it-in-your-project) · [Optional LLM setup](#optional-llm-setup) · [Upgrade](#upgrade-from-251) · [Trial results](#how-much-smaller-does-the-code-get)

## Quickstart

Imagine you maintain an online store. Two parts of checkout calculate a
discount, and you want to keep just one. Start by asking your agent to
trace an existing checkout test. You want to find out which calculation
the test reaches and whether it covers an expired coupon.

**Can I use my codebase?** Lesscode 3.0.0 supports **Python, JavaScript,
TypeScript, Java and Rust** for structural analysis and reviewed discovery.
Use a Git checkout where your agent can run the project's own build and
tests. In a mixed project, the agent should trace the full behavior,
check any language boundary separately and flag missing coverage.
[Support by command](#what-you-can-do-with-it-today) lists the limits.

**How much can I remove?** In [five measured comparisons](#how-much-smaller-does-the-code-get)
the code got **5.6% to 18.8% smaller** by syntax tree leaves. All five
fell short of the substantial reduction threshold. These figures apply
to the selected code. There is no established whole-project percentage.
For checkout, the first useful result might be a missing test.

**Do I need to set up an LLM?** If you already use Codex, Claude Code
or another [supported agent](docs/agents.md#install-globally-for-your-user),
keep using its model. You can also [use the CLI by hand](#try-it-on-one-change).
Only Lesscode's own generation features need the optional model setup below.

### Install

Run the installer on the machine where the agent opens your project.
It installs `lesscode-core` and five skills for your user account.
[Upgrading an existing installation?](#upgrade-from-251) Back up changed
skills before rerunning it. See [installation options](#installation-options)
for custom paths and signature checks.

#### Install the CLI

**Linux or macOS** — Python 3.9+ installs the skills. Without Python, the
installer skips them. Linux binaries need glibc 2.39 or newer. For older
systems, [build from source](#build-from-source).

```sh
curl -fsSL https://github.com/norandom/lesscode/releases/latest/download/install.sh |
  LESSCODE_WITH_MODEL=0 LESSCODE_WITH_KIRO=0 sh
export PATH="$HOME/.local/bin:$PATH"
lesscode-core --version
```

The `export` applies to this shell. If needed, add the same line to your
shell profile so a new agent terminal can find the binary.

**Windows PowerShell** — No Python required. The installer adds the
directory to your user `PATH` for new terminals with the settings below.

```powershell
$env:LESSCODE_WITH_MODEL = '0'
$env:LESSCODE_WITH_KIRO = '0'
$env:LESSCODE_ADD_TO_PATH = '1'
Invoke-RestMethod https://github.com/norandom/lesscode/releases/latest/download/install.ps1 | Invoke-Expression
```

#### Add the five agent skills

The installer does this automatically. Codex, Mistral Vibe and OpenCode
share `~/.agents/skills/`. Existing Claude Code, ZCode and Antigravity
profiles get separate copies. See [agent setup](docs/agents.md) for a
project-only install, a missing profile or Claude Desktop.

### Optional LLM setup

**Using your agent? [Skip to your first prompt](#try-it-in-your-project).**
A message about missing model settings is expected with the commands
above. Discovery and checked refactors still work.

For `regenerate run` or live guide optimization, change
`LESSCODE_WITH_MODEL` from `0` to `1` in the install command and run it
to install `lesscode-model`. Then open a new terminal.

| Platform | Start the setup menu | Check saved settings offline |
| --- | --- | --- |
| Linux or macOS | `lesscode-setup.py` | `lesscode-setup.py --status` |
| Windows PowerShell | `lesscode-setup.ps1` | `lesscode-setup.ps1 -Status` |

1. Select your provider or a compatible local endpoint. Enter the model
   ID and choose a reasoning level. Leave the default if unsure.
2. Enter the API key at the hidden terminal prompt. Keep it out of chat
   and shell commands.
3. Review the endpoint and approve the built-in test if you want to
   proceed. It can incur API charges. A successful test saves the profile
   and key in `~/.lesscode/model.env` as plain text. Keep that file private.
   Run the offline status command above to confirm the saved model.
   See [guided setup](docs/model-endpoint.md#guided-setup) for details.

### Try it in your project

Open a **fresh agent session in the project you want to simplify**.
Run `lesscode-core --version` in its terminal. For this release, expect
`lesscode-core 3.0.0`. Ask the agent to list the five Lesscode skills.
If any are missing, [check the skill locations](docs/agents.md#verify-in-a-new-session).

**1. Trace the behavior without editing.** In Codex, paste the following.
In Claude Code, start with `/lesscode-discovery`. Replace checkout with a
behavior you know in your project.

```text
$lesscode-discovery Trace how checkout applies a discount code.
Use lesscode-core to inventory the components and languages first.
Flag any unsupported part of this behavior before suggesting a change.
Follow a real test through the callers and helpers to the total it changes.
Are there two calculations we could combine? Which cases might the tests
miss? Show the files, evidence and gaps. Stop before editing.
```

For example, the agent might find that both the cart and payment code
calculate discounts, but only the cart checks expiry. Removing one
calculation now could change the price. Look for an answer that names
the exact test, files, difference in behavior and proposed check.

**2. Protect the behavior and check one edit.** If the agent found a
similar gap, continue in the same conversation. Substitute the case it
actually found.

```text
Use deconvolute to measure the related sources together. Use
protect-before-reduce to add a test for an expired coupon. Show that it
passes on the original code and fails when the expiry check is removed.
If the two callers need the same rule, use refactor-in-steps to share it.
Run the project tests. Include all helpers and changed callers in the
comparison. Show the diff, missed faults, and before and after counts of
syntax tree leaves and named nodes. Stop before committing.
```

**3. Read the result.** A passing [step check](docs/steps.md) tells you
which behavior checks passed. The [size verdict](#how-much-smaller-does-the-code-get)
tells you how much code disappeared. An accepted edit can still have a
`marginal` size verdict. If the two rules differ intentionally, keep them
separate. If shared state is the problem, ask for `untangle-state` to
compare the states each caller can change.

[How the skills work together](docs/commands.md#how-one-skill-leads-to-the-next) · [Try the CLI without an agent](#try-it-on-one-change)

## What changed in 3.0.0

- JavaScript now has its own grammar. Python, JavaScript, TypeScript,
  Java and Rust share [reviewed discovery](docs/driver.md#reviewed-discovery).
  A known [test call](docs/driver.md#start-from-a-reviewed-test-call)
  can anchor the same selection of sources on both revisions.
- [Observed steps](docs/steps.md#reviewed-observations) compare ordered
  effects, including state changes before an error. Incomplete evidence
  stays available for inspection and blocks recording and guard approval.
- The [release checks](.kiro/specs/unified-language-support/verification/release/README.md)
  covered one original project per language and a JavaScript-to-TypeScript
  integration. They verified protected repairs and fresh replay. Broad
  searches can still be incomplete, and project tests still require
  the project's own toolchain.

### Upgrade from 2.5.1

**The installer downloads new skills but won't overwrite different
copies.** It adds missing folders and keeps identical ones. If any
installed skill differs, it stops before writing skills. The CLI
may already have been updated, so check both.

1. Move the four changed folders to a backup outside each personal skills
   directory. They are `lesscode-discovery`, `deconvolute`,
   `refactor-in-steps` and `untangle-state`. Keep local edits.
   `protect-before-reduce` is unchanged from 2.5.1.
2. Rerun the [installer](#install-the-cli). For a copyable command see
   [back up and update the skills](docs/agents.md#back-up-and-update-the-skills).
   Refresh [project-local copies](docs/agents.md#copy-the-skills-into-your-project)
   separately. Start a fresh agent session and verify all five skills.
3. Existing Python discovery and legacy receipts retain their original
   meaning. For ordered observations, create a new reviewed plan.
   For JavaScript, supply the review root and snapshot. See the
   [upgrade notes](docs/releases/3.0.0.md#upgrading-from-251).

## How much smaller does the code get?

The [published comparisons](docs/research/2026-11-11/13-density-by-syntax-specimens-restated.md)
measured **5.6% to 18.8% fewer syntax tree leaves** across five source
sets. All five size verdicts were `marginal`. The 3.0.0 release checks
measured behavior and coverage. They provide no new reduction percentage
for JavaScript or for a whole repository.

| Rewrite | Leaves before → after | Fewer leaves | Fewer named nodes |
| --- | ---: | ---: | ---: |
| Java CSVPrinter | 1,420 → 1,341 | 5.6% | 4.4% |
| Rust lifecycle | 1,846 → 1,716 | 7.0% | 7.5% |
| Python lifecycle, 7 files | 11,241 → 10,400 | 7.5% | 8.3% |
| Python report envelope, 6 files | 11,132 → 10,036 | 9.8% | 9.9% |
| TypeScript degradation | 1,283 → 1,042 | 18.8% | 20.9% |

A density `pass` requires at least **400 fewer leaves**, **20% fewer
leaves** and **10% fewer named nodes** together. The Rust example
removed 40.2% of lines with code but only 130 leaves.
[Reproduce it](#1-measure-the-reduction) with the released CLI.

For your own project, count changed callers, helpers and moved code.
Report tests, configuration and dependencies separately. Check that the
same behavior and public contracts survive. A smaller state space or
fewer duplicated rules can still justify a marginal size result.
The [counting rules](docs/ontology.md#source-size-and-ai-usage)
reserve *tokens* for AI usage. The historical JSON field `tokens`
counts syntax tree leaves.

## How it works

[![One real step in a TypeScript project. A rewrite of one function passes every test and is refused, because planted faults that go unnoticed rise from 1 to 7. Nine tests are pinned first. The same rewrite is then accepted, with 11 faults noticed where 3 were before.](docs/figures/checked-step-example.svg)](https://norandom.github.io/lesscode/#example)

*A real step, as recorded in [R93](docs/research/2026-11-11/19-refused-pinned-accepted.md). More examples, with bars before and after and the call graphs: [norandom.github.io/lesscode](https://norandom.github.io/lesscode/).*

A function checked six rules in two long conditions. The rewrite has one rule
per statement and passes every test. `lesscode-core` refused it: it plants small
faults in the changed code, one at a time, in copies of your tree, and after the
rewrite seven of them went unnoticed where one had before. The tests had never
given the function a file with the wrong shape. Nine short tests later, the same
rewrite is accepted.

That is the whole idea, in three moves:

1. **See what your tests protect.** `step plan` lists every function by the
   planted faults your tests let through.
2. **Pin before you cut.** Where a function is not protected, add tests first.
   `step pin` admits a test only when it fails on the fault.
3. **Make it less, and let the check decide.** One small change on one branch.
   `step check` answers accepted or refused, by exit code. You merge, or you
   don't.

See [checked steps](docs/steps.md) and [testability](docs/testability.md)
for the commands and the limits of the evidence. The checked workflow
can use a change written by a developer or an agent.

### Onboarding an existing codebase

Ask `lesscode-discovery` to survey the project and record its current metrics
before edits. For [OpenIDEA kiro-cli](docs/agents.md#brownfield-onboarding),
change the install command to use `LESSCODE_WITH_KIRO=1`. Use
`LESSCODE_WITH_KIRO=only` to add it to an existing installation or
`LESSCODE_WITH_KIRO=0` to skip the offer.

### What should run before every push?

**Keep push checks fast. Run fault tests when the change needs them.** Start
with [one change and one reviewer](docs/adoption.md) before adding a hook.

| When | What to do |
| --- | --- |
| Before a refactor | Trace one behavior with `lesscode-discovery`. Measure its files together and include them in `step plan` to see which planted faults the tests miss. |
| Before editing risky code | Add tests for missed behavior. Use `step pin` to show each test passes on the original code and fails on the fault. |
| After a declared step | Run `step check`, review the verdict and commit it. Recheck if the covered code, tests or declaration change. |
| Before every push | Run your usual fast tests. For declared steps, use `step guard` to verify the committed verdict still matches. It reuses the result without rerunning fault tests. |
| In CI | Run the project suite. If the team requires checked steps, enforce the guard on the pushed revision so a skipped local hook cannot bypass it. |

For local automation, choose [`step install-hook`](docs/steps.md#6-the-boundary-step-guard-and-the-hook)
for the guard and configured budgets, or [`deconvolute install-hook`](#5-stop-a-push-that-breaks-the-ceilings)
for budgets alone. Both write the same Git hook. Neither runs your regular test suite.
The guard passes branches with no declared step.

## What you can do with it today

The native engine can analyze source without a project runtime. Running
tests needs your own build tools and commands. The CLI writes JSON
receipts for review. The optional [research workflow](#what-is-not-checked)
uses a configured model endpoint for regeneration.

| You want to know | Command | Works on |
| --- | --- | --- |
| Which components and languages are present? | [`deconvolute inventory`](docs/driver.md#reviewed-discovery) | All five, with exclusions and support reported per component |
| Is this rewrite a substantial reduction or a cosmetic one? | `deconvolute density` | Python, TypeScript, JavaScript, Java, Rust |
| Where does this file decide behaviour and write state? | `deconvolute analyze` | Python, TypeScript, JavaScript, Java, Rust |
| Which callers, helpers and tests should I inspect for one function? | [`deconvolute discover`](docs/driver.md#reviewed-discovery) | Legacy Python up to 100 files. With `--reviewed`, all five within the [inventory limits](docs/driver.md#reviewed-discovery) |
| Which functions of these files call which, by name? | `deconvolute measure-scope` | Python, TypeScript, JavaScript, Java, Rust |
| Do two versions of a piece of behaviour differ inside stated ranges? | `deconvolute bound-check` | any language; you supply the expressions, the commands and an SMT solver |
| Which small faults can be planted in this file? | `deconvolute mutate` | Python, TypeScript, JavaScript, Java, Rust |
| Which of those faults do my tests catch? | `deconvolute run` | All five with project commands and required review inputs |
| After this small change, do my tests still pass and still catch planted faults as often as before? | `step check`, with `step plan`, `pin`, `record`, `guard` | Original four in Git. [Observed checks](docs/steps.md#reviewed-observations) cover bounded projects in all five |
| Is this language pack fit for use? | `deconvolute admit-pack` | any pack for a compiled-in grammar |
| Are my files still within their agreed size ceilings? | `budgets` | Rust only so far |
| Can a push be stopped when those ceilings are broken? | `deconvolute install-hook` | a Git repository with a budgets file (Rust only so far) |

`deconvolute run` and `step plan`, `step pin` and `step check` are the commands
that execute your project's commands. They do so in copies of your source tree
under a work directory you name, never in the tree itself, and they refuse a
work directory inside or around the source. `deconvolute bound-check` runs the
solver and the commands its target file names, as written, in a new output
directory. It copies nothing. `step check` writes a verdict and evidence.
`step record` writes to the ledger. The hook installers change Git hooks.
`analyze`, `mutate` and `run` share one engine,
described in [the driver guide](docs/driver.md). Language packs define
structural rules. Adapters handle language-specific resolution and observations.

Read [what is not checked](#what-is-not-checked) before you rely on a result.
Releases before 1.1.0 had different `analyze` and `mutate` commands, bound to
this project's experiment specimens; their limits are in
[R55](docs/research/2026-11-10/01-released-binary-adopter-dogfood.md).

## Installation options

The [installer](#install-the-cli) checks the archive's SHA-256 digest
and copies the binary to a user directory without administrator privileges.

| Platform | Release archive | Default install directory |
| --- | --- | --- |
| Linux x86_64 | `lesscode-core-x86_64-unknown-linux-gnu.tar.gz` | `~/.local/bin` |
| Linux aarch64 | `lesscode-core-aarch64-unknown-linux-gnu.tar.gz` | `~/.local/bin` |
| macOS Apple Silicon | `lesscode-core-aarch64-apple-darwin.tar.gz` | `~/.local/bin` |
| macOS Intel | `lesscode-core-x86_64-apple-darwin.tar.gz` | `~/.local/bin` |
| Windows x86_64 | `lesscode-core-x86_64-pc-windows-msvc.zip` | `%LOCALAPPDATA%\Programs\lesscode-core\bin` |

Options, set as environment variables before running the script:

- `LESSCODE_VERSION=3.0.0` installs that release instead of the latest.
- `LESSCODE_INSTALL_DIR=/some/dir` changes the target directory.
- `LESSCODE_ADD_TO_PATH=1` (Windows only) appends the directory to your user
  `PATH`. The quickstart enables it. Without it the script leaves `PATH` alone.
  On Linux and macOS the script never edits shell profiles.
- `LESSCODE_WITH_SKILLS=0` skips the per-user skill installation.
- `LESSCODE_WITH_MODEL=1` installs the model helper without prompts. Set it
  to `0` to skip the helper. By default an interactive installation with setup support
  installs the helper and offers [model setup](docs/model-endpoint.md#guided-setup).
  CI and noninteractive installs skip the menu.

The Linux binaries are built on Ubuntu 24.04 and need glibc 2.39 or newer. On
an older distribution, or on any other platform, build from source. You can
also download an archive and its `.sha256` file by hand from the
[releases page](https://github.com/norandom/lesscode/releases/latest); each
archive contains the binary, the license and the third-party notices.

See [release signing](docs/release-signing.md#verify-a-download) to verify
the archive signature, installer checksums and GitHub build provenance.

### Build from source

The tool itself is written in Rust, whatever language you use it on. To build
it you need Rust 1.98.1 and a C compiler. [native/README.md](native/README.md) lists
the per-platform prerequisites.

```sh
cargo +1.98.1 build --release --locked --manifest-path native/Cargo.toml
```

The binary is written to `native/target/release/lesscode-core`
(`lesscode-core.exe` on Windows), or under `CARGO_TARGET_DIR` if you set it.

## Try it on one change

### 1. Measure the reduction

From the root of a Lesscode checkout, compare the two Rust examples.

```sh
lesscode-core deconvolute density --lang rust \
  --baseline native/adapters/rust/baseline_lifecycle.rs \
  --candidate native/adapters/rust/candidate_lifecycle.rs
```

This example exits with code 1 and prints a `marginal` receipt. For
your own files, change both paths and choose `python`, `javascript`,
`typescript`, `java` or `rust`. JavaScript also requires
[`--review-root` and `--expect-snapshot`](docs/driver.md#reviewed-discovery).
Use `--out` to save a receipt outside your source tree. The Rust
receipt includes these values, rounded here for readability.

```json
{
  "receipt": "deconvolution-density-v2",
  "baseline_size": { "tokens": 1846, "nodes": 1460, "lines": 249 },
  "candidate_size": { "tokens": 1716, "nodes": 1350, "lines": 149 },
  "token_reduction_pct": 7.04,
  "tokens_removed": 130,
  "node_reduction_pct": 7.53,
  "line_reduction_pct": 40.16,
  "thresholds": { "min_token_reduction_pct": 20.0, "min_tokens_removed": 400, "min_node_reduction_pct": 10.0 },
  "passed": false,
  "verdict": "marginal"
}
```

Both counts exclude comments. The [size thresholds](#how-much-smaller-does-the-code-get)
ignore layout. A file that fails to parse gives exit code 3.

### 2. List the write sites

```sh
lesscode-core deconvolute analyze --lang typescript \
  --source src/session.ts --out receipts/analysis.json
```

The receipt lists every place the file decides behaviour (`sites`), each state
write as `file:line`, the function boundaries, and each construct the
language pack declares it cannot follow (for example `unsafe` code) under
`gaps`. With `--frame-spec FILE` you supply a JSON file whose
`allowed_write_sites` lists the sites you allow (the file also needs
`permitted_shell_locations` and `failure_invariants`, which may be empty
lists), and any other site is reported under `violations`. Exit code 0 means no gaps and no
violations; 1 means at least one.

### 3. See which faults your tests catch

Write a run configuration that names the files, your test command and, if
needed, setup and build commands (the fields are in
[the agnostic driver](docs/driver.md#run-configuration)):

```json
{
  "language": "python",
  "source_root": "../my-project",
  "files": ["pkg/ratelimit.py"],
  "test_paths": ["tests/"],
  "setup": [["uv", "sync", "--quiet"]],
  "test": ["uv", "run", "--no-sync", "python", "-m", "pytest", "tests/test_ratelimit.py", "-q", "-x"],
  "runner_evidence_patterns": [" passed", " failed", " error"],
  "invalid_exit_codes": [2, 3, 4, 5]
}
```

```sh
lesscode-core deconvolute run --config run.json --work /some/scratch/dir \
  --workers 6 --out receipts/run.json
```

The driver copies the source tree into the work directory once per worker,
checks that your tests pass there unmutated, plants one fault at a time, runs
your commands, restores the file and verifies the restoration. The receipt
classes every fault as `killed`, `survived`, `invalid`, `timeout` or `error`.
Exit code 0 means the run is complete, 2 that some faults ended in `error`, 3
that the run is void and nothing in it may be relied on. Stopping the run with
Ctrl-C kills your commands, restores the copy and ends the run as void; faults
already classed are kept and reused by the next run.

### 4. Hold files to size ceilings (Rust only so far)

The budget command measures Rust files.
Write a budgets file that names every `.rs` file under the root you govern:

```json
{
  "files": [
    { "path": "lib.rs", "owner": "core team", "allocation": "public arithmetic API" }
  ]
}
```

```sh
lesscode-core budgets --config complexity-budgets.json --root src --out receipts/budgets.json
```

Paths are relative to `--root`. The size limits exclude comments and
recognised test code. The defaults are 2,800 syntax tree leaves and 300
logical units per file, with 560 leaves per function.
Set `max_tokens`, `max_logical_units` or
`max_fn_tokens` per file to change that. An entry written for release 1.1.1
or earlier, with `max_physical_lines` or `max_fn_lines`, is still held to
those ceilings in lines until you replace them. A `.rs` file that is not
listed fails the check, as does a listed file that is missing or over a
ceiling. Exit code 0 means every file is within budget. This
repository's own file is [native/complexity-budgets.json](native/complexity-budgets.json).

### 5. Stop a push that breaks the ceilings

```sh
lesscode-core deconvolute install-hook
```

This writes `.git/hooks/pre-push`. On each push the hook looks for
`complexity-budgets.json` with a `src` directory at the repository root (or
`native/complexity-budgets.json` with `native/src`) and runs the budget check.
A violation blocks the push and names the files.

Know these three things before you install it:

- The hook calls `lesscode-core` by name. If the binary is not on `PATH`,
  every push fails with `lesscode-core: not found` until you fix `PATH` or
  delete `.git/hooks/pre-push`.
- `LESSCODE_SKIP_HOOK=1 git push` skips the check for one push. It only works
  when the binary can be found.
- In a repository without a budgets file the hook passes without checking
  anything.

`install-hook` refuses to replace an existing `pre-push` hook unless you pass
`--force`.

### 6. Refactor in checked steps

From release 1.2.0. A step is one small change on one branch with one small
spec. You declare it in a file, commit the change, and
ask:

```sh
lesscode-core step check --declaration .kiro/specs/one-exit/step.json --work ../work
```

The declaration names the language and your own test command, so the same
command judges a pytest project, a Node one, a Maven one or a Cargo one. Exit
code 0 means: the change stays in the files you declared, the scope did
not grow beyond the limit you set, your tests pass before and after, and in no
function do more planted faults go unnoticed than before. Exit code 1 refuses
the step and names the reason. `step record` puts an accepted step on a ledger
in your repository, and `step guard`, as a pre-push hook or a pipeline job,
lets a step branch through only with a verdict for exactly the committed code,
tests and declaration.

Before a change, `step plan` shows per function which planted faults your
tests notice, and `step pin` tells you whether a new test pins one they did
not. The tooling writes neither tests nor refactorings; it judges what a person
or a model wrote. The whole procedure, with real steps taken in TypeScript,
Java and Rust projects, is in [docs/steps.md](docs/steps.md); an agent skill that walks the phases is
[refactor-in-steps](.agents/skills/refactor-in-steps/SKILL.md). The skill
cannot accept a step; only the exit codes can.

## What is not checked

- No command establishes that a rewrite behaves the same as the original.
  `deconvolute run` measures how sensitive your tests are to planted faults: a
  fault they do not catch is a place where a cut is not protected. A run in
  which every fault is caught is not an equivalence proof.
- The planted faults are these: a negated or altered condition, a
  removed failure signal, a dropped state write, two adjacent checks swapped,
  and a changed call argument. Other faults (an element dropped from a list, a
  removed chained call, what a process prints) are not planted.
- In typed languages a share of the planted faults does not compile. They are
  reported as `invalid` and say nothing about your tests; each still costs a
  build.
- Speed is your project's own build and test time per fault. Measured here:
  under a second per fault for a Python file, several seconds for Java, and
  five to twenty seconds for Rust, which rebuilds the crate each time.
- Copies must not share a build cache, in any language. The case we hit is
  Cargo with a global `CARGO_TARGET_DIR`: set
  `"env": {"CARGO_TARGET_DIR": "target"}` in the run configuration, otherwise
  copies run each other's builds and the run is voided
  ([details](docs/driver.md#run-configuration)). A build tool that keeps its
  output outside the project directory needs the same care.
- The five-language release check covered one reviewed responsibility
  per project. It does not establish support for every framework or dialect.
- Five languages have a pack. Another needs its grammar compiled into the
  binary and a pack that `admit-pack` accepts.
- The budget check reads the files in your working tree, not the commits being
  pushed. It is the one command that covers Rust only.
- The hook that `deconvolute install-hook` writes checks complexity budgets
  only, and from release 1.0.2 it treats every branch the same. The hook that
  `step install-hook` writes also runs the step guard. Version 1.0.1 prints a note on `refactor/*`
  and `deconvolute/*` branches but performs no additional analysis on them.
- Receipts written with `--out` may be placed anywhere, including inside your
  source tree, and an existing file is overwritten.
- An accepted step is not shown to behave the same. It passed your tests and
  lost no fault sensitivity in the functions that were run. What the step
  commands cannot check at all is listed in
  [docs/steps.md](docs/steps.md#what-no-command-checks).

The research pipeline behind the published experiments (recorded behavior,
bounded finite-domain comparison, mutation scoring against real test suites,
model-driven regeneration) lives in the library and in the `prepare`, `compare`,
`admission`, `surface` and `regenerate` commands. Those need frozen manifests,
recorded evidence and per-specimen setup, and `regenerate` sends prompts to a
model endpoint you configure. It does that through `lesscode-model`; the
[model endpoint page](docs/model-endpoint.md) covers the endpoint file, the
check command and what the tool does while an endpoint makes it wait. Start from the
[working paired example](docs/reports/native-core-readiness.md) if you want to
use them; they are not a one-command workflow yet.

## Try it with one reviewer first

Use the first trial to find out whether the receipts help a review you already
do. Choose one module whose owner and regular reviewer are both willing, agree
beforehand what a `marginal` or failing receipt will mean, and compare the
receipt with the diff. The [adoption guide](docs/adoption.md) describes that
trial, when to stop, and what to settle before turning a check into a gate.

## Evidence

The project keeps a dated research log with the experiments, the failed
attempts and the revisions to its hypotheses.

- [Research log](docs/research/README.md): the latest decision first, then the
  record by date.
- [Multi-language synthesis (R53)](docs/research/2026-11-09/11-multi-language-deconvolution-synthesis.md):
  the original study reported line counts. [The later syntax measurements](#how-much-smaller-does-the-code-get)
  separate layout changes from code removed. The next entry revisits the tests.
- [The specimen controls rerun through the driver (R75)](docs/research/2026-11-11/01-specimen-controls-rerun-through-driver.md):
  what the earlier "4 of 4 killed" figures were, and what the project's own
  tests catch when the driver plants faults in the same code.
- [Three real steps through the step commands (R92)](docs/research/2026-11-11/18-three-real-steps.md):
  one each in Rust, Java and TypeScript, all accepted, with the numbers before
  and after.
- [A step that was refused, pinned and then accepted (R93)](docs/research/2026-11-11/19-refused-pinned-accepted.md),
  and the fault in the driver that it uncovered.
- [Native driver on five real scopes (R73)](docs/research/2026-11-10/19-native-driver-batches-on-gate-scopes.md):
  `deconvolute run` gives 556 of 556 mutants the class the Python prototype gave.
- [Self-application (R54)](docs/research/2026-11-09/12-dogfood-self-application-synthesis.md):
  the native test suite on a clean clone and the pre-push hook tests.
- [Released binary on this repository (R55)](docs/research/2026-11-10/01-released-binary-adopter-dogfood.md):
  what an adopter's first session finds, including the gaps listed above.
- [Proxy routing trial](docs/experiments/proxy-routing-trial/README.md): a real
  replacement that removed 23 lines with 1,172 tests passing.

Those results describe specific specimens under finite checks. They are not a
claim that the tool will reduce your code by a similar amount, and they are not
equivalence proofs.

## Documentation

- [Documentation index](docs/README.md)
- [Native core: build, prerequisites, licenses](native/README.md)
- [Architecture and how to add a language](docs/multi-language-deconvolution.md)
- [CI and release workflows](docs/ci-validation.md)
- [Model endpoint for `regenerate`](docs/model-endpoint.md)
- [Agent skill for deconvolution](.agents/skills/deconvolute/SKILL.md)
- [Refactoring in checked steps](docs/steps.md), [why it works this way](docs/testability.md),
  and the [agent skill](.agents/skills/refactor-in-steps/SKILL.md)

Native checks run on Linux x86_64 and aarch64, Windows x86_64, and macOS on
Intel and Apple Silicon. The earlier Python prototype (`lesscode-baseline`) was
retired at commit `fd0b5b9`; its guides remain under `docs/` and are marked as
archived.

## Where the project is going

1. Steps that are harder than the ones taken so far: functions no test reaches,
   which need a fake before they can be pinned, and per-test evidence that
   [openidea-kiro](https://github.com/norandom/openidea-kiro) can accept for a
   step's spec.
2. Slice B, hardening against drift in model output: wherever a model writes
   something the tool then relies on (today: a language pack), measure how
   much its answers vary between runs and between models, and keep a
   mechanical barrier that admits only what passes. Measured on two models
   with two prompt-optimisation engines and closed for now; see the
   [closing summary](docs/reports/slice-b-drift-hardening.md).
3. Deterministic rewrites and synthesis: extend concolic extraction and bounded
   synthesis to more language semantics and idiomatic transformations.

## License

Lesscode is licensed under the [MIT License](LICENSE). Third-party dependencies
and fixtures retain their own licenses and notices; see the
[native dependency inventory](native/LICENSES.md).

## Citation

Releases are archived on Zenodo; the DOI badge above resolves to the latest
archived release. Citation metadata is in [CITATION.cff](CITATION.cff).
