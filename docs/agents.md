# Install the Lesscode skills

Install [lesscode-core](https://github.com/norandom/lesscode#install) on the machine that runs the project tests.
Check `lesscode-core --version` in the agent's terminal. The binary measures code and runs
checks. The five skills tell the agent how to choose the work and interpret those checks.

Use the [project vocabulary](ontology.md) when reporting a change. Name
the system under test and the operation it provides before describing a
test case. Report code size in syntax tree leaves and named syntax nodes.
Reserve tokens for AI model usage.

See the [skill and command index](https://github.com/norandom/lesscode/blob/main/docs/commands.md)
for the phases, command outputs and next steps.

## Install globally for your user

Global here means available across projects for one OS account. Start a fresh agent session
after installation. No administrator access, shell profile changes or Git hooks are needed.

**From v2.5.0**, the standard installer includes the skills and sets them up
automatically using PowerShell on Windows or Python 3.9+ on Linux and macOS.
For the [3.0.0 upgrade](https://github.com/norandom/lesscode#upgrade-from-251),
back up the four changed skills from 2.5.1 outside each destination below.
Move older or locally edited copies aside before rerunning the installer.
Check project-local copies separately. The CLI version alone cannot tell
you whether the skills were refreshed.

**For v2.4.0 only**, the skills ship separately. Extract the entire
[skills ZIP](https://github.com/norandom/lesscode/releases/download/v2.4.0/lesscode-skills.zip)
including hidden directories. From the extracted directory use Python 3.9+ with your
home directory as the destination. Omit clients you do not use.

```sh
python3 scripts/install-skills.py "$HOME" codex vibe opencode claude-code zcode
```

```powershell
py -3 scripts/install-skills.py "$HOME" codex vibe opencode claude-code zcode
```

For Antigravity with v2.4.0, copy the five complete folders from the extracted
`.agents/skills/` into `~/.gemini/config/skills/`. Its project and personal paths differ.

| Client | Personal location | How the installer selects it |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `~/.agents/skills/` | Shared default |
| [Mistral Vibe](https://docs.mistral.ai/vibe/code/cli/skills) | `~/.agents/skills/` | Shares the Codex copy |
| [OpenCode](https://opencode.ai/docs/skills) | `~/.agents/skills/` | Reads the shared copy through compatibility discovery |
| [Claude Code](https://code.claude.com/docs/en/skills) | `~/.claude/skills/` | Existing `~/.claude/` profile or explicit `claude-code` |
| [ZCode](https://zcode.z.ai/en/docs/skill) | `~/.zcode/skills/` | Existing `~/.zcode/` profile or explicit `zcode` |
| [Antigravity](https://antigravity.google/docs/skills/) | `~/.gemini/config/skills/` | Existing `~/.gemini/config/` profile or explicit `antigravity` |
| [Claude Desktop](https://support.claude.com/en/articles/12512180-use-skills-in-claude) | Account uploads | [Prepare and upload five ZIPs](#copy-the-skills-into-your-project) manually |

The installers check the archive digest before copying the skills. Windows needs
no Python. On Linux and macOS without Python, the CLI still installs and reports
the skipped skills. Set `LESSCODE_WITH_SKILLS=0` to skip copying the skills. An existing modified
skill stops the skill copy. Review and move conflicting directories aside before retrying.
The binary may already have been copied.

Run either of these from the checkout or extracted core directory to install skills alone.
Windows users without Python can copy the five complete folders from
`.agents/skills/` into the chosen personal location in the table above.

```sh
# Shared default plus detected personal profiles
python3 scripts/install-skills.py --global

# Only the selected destinations, even before first launch
python3 scripts/install-skills.py --global vibe claude-code antigravity
```

## Back up and update the skills

When moving from 2.5.1 to 3.0.0, four skills changed. The installer
downloads their new files with the CLI but stops if any installed copy
differs. It can leave the binary updated and the skills unchanged.

**Linux and macOS with Bash** — Review the four folder names first.
The commands below move those folders out of the known personal profiles,
print the backup location and reinstall the CLI and skills. They leave
`protect-before-reduce` in place and skip optional model and Kiro setup.

```bash
(
  set -euo pipefail
  backup=$(mktemp -d "$HOME/lesscode-backup.XXXXXX")
  echo "Backup in $backup"
  for p in .agents .claude .zcode .gemini/config; do
    mkdir -p "$backup/$p"
    for s in lesscode-discovery deconvolute refactor-in-steps untangle-state; do
      dir="$HOME/$p/skills/$s"
      if [ -d "$dir" ]; then mv "$dir" "$backup/$p/"; fi
    done
  done
  curl -fsSL https://github.com/norandom/lesscode/releases/latest/download/install.sh | LESSCODE_WITH_MODEL=0 LESSCODE_WITH_KIRO=0 sh
  "$HOME/.local/bin/lesscode-core" --version
)
```

**Windows PowerShell** — In the [personal locations](#install-globally-for-your-user)
above, move the same four folders into a backup outside the skills
directories. Keep each profile's backup separate. Rerun the
[PowerShell installer](https://github.com/norandom/lesscode#install-the-cli)
and open a new terminal.

On all platforms, compare local customizations with the installed skills
before restoring edits. If the installer names another conflicting
directory, back it up and move it aside before retrying. Project-local
copies require a [separate update](#copy-the-skills-into-your-project).
[Verify in a fresh session](#verify-in-a-new-session) even if the binary
already reports 3.0.0.

## Copy the skills into your project

Download `lesscode-skills.zip` from the [release](https://github.com/norandom/lesscode/releases)
that matches the binary and extract the entire archive, including the hidden `.agents` folder.
If the release predates the bundle, use a checkout of Lesscode containing `scripts/install-skills.py`.
From the extracted folder or checkout, use Python 3.9+ and name one or more agents.
Replace the example path with the root of the project you want to simplify.

```sh
python3 scripts/install-skills.py "/path/to/project" vibe claude-code antigravity
```

```powershell
py -3 scripts/install-skills.py "D:\Source\my-project" codex opencode zcode
```

| Client | Installer argument | Destination relative to project |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) | `codex` | `.agents/skills/` |
| [Mistral Vibe](https://docs.mistral.ai/vibe/code/cli/skills) | `vibe` | `.agents/skills/` in a trusted project |
| [Antigravity](https://antigravity.google/docs/skills/) | `antigravity` | `.agents/skills/` |
| [OpenCode](https://opencode.ai/docs/skills) | `opencode` | `.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) | `claude-code` | `.claude/skills/` |
| [ZCode](https://zcode.z.ai/en/docs/skill) | `zcode` | `.zcode/skills/` |
| [Claude Desktop](https://support.claude.com/en/articles/12512180-use-skills-in-claude) | `claude-desktop` | `lesscode-uploads/` with five ZIPs |

For a manual install, copy the five complete subdirectories of `.agents/skills/` into the
destination above. For example, Claude Code should see `.claude/skills/deconvolute/SKILL.md`
and `.claude/skills/protect-before-reduce/templates/tasks.md`. Keep the references and templates.
Clients sharing a destination need only one copy. The installer skips matching skill directories
and stops on conflicts. To update, review and move the old five directories or ZIPs aside first.
It leaves global settings, hooks and project instructions alone.

For Claude Desktop run `python3 scripts/install-skills.py . claude-desktop` in the extracted
folder. Upload each ZIP separately in Claude's Skills settings and enable all five.
An uploaded skill gives instructions only. If the session lacks a terminal with project access,
run the checks locally and supply the receipts. Never infer a pass from the instructions.

## Brownfield onboarding

For an existing repository, the Lesscode installer (v2.5.1 or later) offers
[OpenIDEA kiro-cli 1.1.0](https://github.com/norandom/openidea-kiro/releases/tag/v1.1.0)
as an optional, separate executable.

| `LESSCODE_WITH_KIRO` | Action |
| --- | --- |
| Unset | Offer it in a supported interactive terminal. Skip in CI. |
| `1` | Include the CLI when installing Lesscode. |
| `only` | Add just the CLI without reinstalling Lesscode or changing skills or model settings. |
| `0` | Skip the offer. |

On Linux x64 and macOS Intel or Apple Silicon, add just the CLI with this command.

```sh
curl -fsSL https://github.com/norandom/lesscode/releases/download/v2.5.1/install.sh | LESSCODE_WITH_KIRO=only sh
```

On Windows x64, use PowerShell.

```powershell
$env:LESSCODE_WITH_KIRO = 'only'
try { Invoke-RestMethod https://github.com/norandom/lesscode/releases/download/v2.5.1/install.ps1 | Invoke-Expression } finally { Remove-Item Env:LESSCODE_WITH_KIRO }
```

The installer verifies the archive against the pinned SHA-256 digest and
puts the executable in the Lesscode binary directory. If another product
occupies the command name, use the printed `openidea-kiro-cli` path instead.
OpenIDEA publishes no Linux ARM64 binary for this version. No editor plugin,
hook, baseline or project files are installed by this option.

Start with `lesscode-discovery` and ask it to onboard the existing project.
The [brownfield checklist](https://github.com/norandom/lesscode/blob/main/.agents/skills/lesscode-discovery/references/brownfield.md)
covers the initial inventory, missing `.kiro/specs/`, untracked files and
baseline decisions. Use the actual path printed by the installer. Compare
against the commit recorded before editing.

```sh
kiro-cli code config
kiro-cli code check --all --show-highest
# After the change, substitute the recorded commit for BASE_SHA.
kiro-cli code check --changed BASE_SHA
```

OpenIDEA's [code rules](https://github.com/norandom/openidea-kiro/blob/v1.1.0/docs/code-rules.md)
cover Rust, Python, TypeScript and JavaScript. Review the coverage line and
cross-check the repository inventory. Java has no measurement profile here.

| Scope | Measurements |
| --- | --- |
| Routine | Cyclomatic complexity, maximum nesting, parameters, code lines, statements and lines per statement |
| Type | Methods and fields where supported. Python has no field count. |
| File | Code lines, function and type counts and maximum cyclomatic complexity |
| Across files | Duplicate blocks, similar routines, scattered definitions and state, and positional data access |
| Revision comparison | New, pre-existing, improved and worsened findings, net statement and code-line changes |

The Lesscode step hook separately looks for `tools/bin/kiro-cli` or
`tools/bin/kiro-cli.exe` to audit specs. That hook does not run code metrics.
Keep the metrics comparison separate from the behavior and fault checks.

## Verify in a new session

Open the target project and ask the agent to list the five workflows and read the experiment
record under `lesscode-discovery/references/`. If it cannot, check the project root, skill
settings and directory nesting. Try this read-only prompt first.

> Use lesscode-discovery. Survey all project areas before picking a target.
> Identify the components and languages, then trace one responsibility through its helpers and
> state changes to the tests. Show what could disappear, what would replace it, and which
> files need to be measured together. Stop before editing.

## Steering for the project

Copy this guidance into your project's agent instructions if you want it active before skill selection.

> Start with `lesscode-discovery`. There is no default language. Survey the repository
> layout, workspace members, build targets and entry points before choosing a target.
> Never stop at the first supported files. Explain what each relevant component does
> and follow one behavior across all involved languages. Check tool support per operation.
> State partial coverage and decline an assessment if essential checks are unavailable.
> Never substitute an easier target. Never loop over files
> and treat independent scores as a verdict. Trace callers, helpers, writes and tests across
> files. Check for an existing implementation or library before adding another abstraction.
> Use `deconvolute` to separate decisions from effects or `untangle-state` for scattered state.
> Use `refactor-in-steps` for a small checked change and `protect-before-reduce` when tests
> miss faults. Compare the whole replacement, including new helpers, wrappers and changed
> callers. Report what the tests missed and any limits on the scope.

### Check a mixed project

Suppose a TypeScript client sends an order to a Java service that invokes
a native library. Two Python scripts prepare test fixtures. For an order
validation review, inspect the client request, service handler, library binding
and integration tests. The scripts matter if they affect the evidence. Their
presence alone says nothing about where the validation lives.

Measure related files together within each supported language. Verify the
interfaces separately. If the library is missing and its behavior cannot
be checked, describe the portion you can trace and decline an end-to-end
verdict. For current source builds, start with [inventory and reviewed discovery](https://github.com/norandom/lesscode/blob/main/docs/driver.md#reviewed-discovery)
for each of Python, TypeScript, JavaScript, Java and Rust. Recheck the
snapshot after a change. Name edges and candidate calls need independent
binding and execution evidence. Report structural gaps even when an
[observed check](https://github.com/norandom/lesscode/blob/main/docs/steps.md#reviewed-observations) verifies a particular
runtime path. A joint claim needs the integrated result for that path.
For a known test call, [trace its receiver](https://github.com/norandom/lesscode/blob/main/docs/driver.md#start-from-a-reviewed-test-call)
with the pinned snapshot, caller path and one-based call line. Confirm
the exact test entry and check both committed source selections.
The legacy example below applies only to Python.

### Find a Python responsibility

With Lesscode 2.4.0 or later, start from a function whose behavior you can
describe. For example, suppose checkout calls apply_discount in src/pricing.py.
Run this at the project root with separate src and tests directories.

```sh
lesscode-core deconvolute discover --lang python --root . --source-root src --test-root tests --file src/pricing.py --function apply_discount
```

The command reads up to 100 Python files without executing them. Repeat
`--source-root` and `--test-root` for disjoint trees. Use repository-relative
paths with forward slashes. Add `--line` with the declaration line for
duplicate names. Include manifest or lock files with repeated `--reference`.
Pass the returned `snapshot` back as `--expect-snapshot` to detect stale inputs.

1. Inspect `calls.incoming`, `calls.outgoing` and `exports`. A target with
   an unresolved resolver status and import evidence is a suggestion.
   Check its import lines and any competing `calls.alternatives`.
2. Read `calls.direct_tests` separately from `leads.indirect_tests`.
   Inspect assignment sites and field mentions, especially different
   receivers. Neither a name match nor a test call proves protection.
3. Review exclusions, missing runtime contracts and calls beyond the
   first hop. Record additions and omissions. The JSON always requires
   review. A failed or truncated scan is insufficient for scope selection.

After confirming checkout and pricing belong together, measure both.

```sh
lesscode-core deconvolute measure-scope --lang python --root . --file src/checkout.py --file src/pricing.py
```

Use the same reviewed production paths in the plan and list tests separately.
For a legacy binary or an incomplete scan, trace the remaining relationships
manually and identify the unverified parts. Do not silently drop files to meet the limit.

### Why the files belong together

Suppose `checkout.py` calls `apply_discount` in `pricing.py`. Give the
[driver](https://github.com/norandom/lesscode/blob/main/docs/driver.md) both files in one invocation from the project root.

```sh
lesscode-core deconvolute measure-scope --lang python --root . --file checkout.py --file pricing.py
```

Separate runs cannot count the edge between them. The match is by name, so verify it in the
source. Moving 40 lines out of checkout into a 45-line helper makes checkout look smaller
while the implementation grows by five lines. Test the discount through checkout as well.

Use the relevant production files together in the [step plan](https://github.com/norandom/lesscode/blob/main/docs/steps.md) run configuration
and declare the test paths separately. Keep the edit small and within the approved scope.
Single-file write analysis, fault generation and size budgets remain useful diagnostics.
A single file can cover a whole responsibility when the trace supports that conclusion.
If a required file is out of bounds, report the gap and limit the claim.

## Choose the goal before running tests

Ask for a short proposal first. What can disappear? Which behavior must survive?
What would make us keep the original? Pick a case with a concrete answer and a
repeatable test command. Keep the existing design if a replacement would only
move complexity or change an important rule.

| Goal | First move | Evidence worth reviewing |
| --- | --- | --- |
| Remove duplicate work | Compare the variants and inventory installed APIs once per revision. Separate policy from repeated mechanics. | Syntax tree leaves and statements in production code across the replacement, plus test and support costs. In the [proxy trial](https://github.com/norandom/lesscode/blob/main/docs/experiments/proxy-routing-trial/README.md), sharing parsing retained policy that a library substitution lost. |
| Simplify state | Trace which combinations can be written, reached and observed. Look for independent flags that describe a single choice. | Count possible states, writes and tested transitions. [SharedFrame](https://github.com/norandom/lesscode/blob/main/docs/research/2026-11-23/10-shared-frame-rework.md) went from 16 writable combinations to 6 while growing by 57 syntax tree leaves. Report that tradeoff explicitly. |
| Protect a risky change | Run `step plan` on the selected responsibility. Inspect each missed fault for an observable consequence. | A test that passes on the original and fails on a specific fault. In [one TypeScript step](https://github.com/norandom/lesscode/blob/main/docs/research/2026-11-11/19-refused-pinned-accepted.md) all tests passed while missed faults rose from 1 to 7. Nine pins brought the count back to 1. |

### Spend the test budget where it changes a decision

1. **Map first.** Trace one entry point and verify name matches in the source.
   Run the unchanged tests. Resolve unstable results before relying on mutation counts.
2. **Plan once for that scope.** Each planted fault can cost a build and test run.
   Include relevant callers in the step declaration's `scope`. The check exercises
   changed functions, their in-scope callers and explicit `focus` functions.
   A plan with no faults planted gives no evidence about protection.
3. **Read survivors before writing tests.** Pin an observable failure. Use a separate
   protection stage for many gaps. In [one renderer trial](https://github.com/norandom/lesscode/blob/main/docs/research/2026-11-24/09-protect-stage-yuv.md),
   11 of 12 misses affected debug labels. Submit justified write-offs for owner review.
4. **Change one thing.** Commit pins separately. Run `step check`, record the verdict
   with `step record`, commit it and run `step guard`. Report any refusal or incomplete
   run. Review the diff, the goal metric and untested behavior even after a pass.

Keep work copies outside the project and isolate their build outputs. Declare
`test_paths`. The [driver cache](https://github.com/norandom/lesscode/blob/main/docs/driver.md#run-configuration)
can miss changes to another source file. If a helper changes while the caller under
test stays identical, use a fresh external work directory for the affected step run
or `--no-reuse` for `deconvolute run`. A cached caller result could otherwise
describe the old helper.
