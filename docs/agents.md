# Install the Lesscode skills

[Open the documentation index](https://github.com/norandom/lesscode/blob/main/docs/README.md) · [Follow the first change](https://github.com/norandom/lesscode/blob/main/docs/first-change.md)

Install [lesscode-core](https://github.com/norandom/lesscode/blob/main/docs/install.md) on the machine that runs the project tests.
Check `lesscode-core --version` in the agent's terminal. The binary measures code and runs
checks. The five skills tell the agent how to choose the work and interpret those checks.

Use the [project vocabulary](https://github.com/norandom/lesscode/blob/main/docs/ontology.md) when reporting a change. Name
the system under test and the operation it provides before describing a
test case. Report code size in syntax tree leaves and named syntax nodes.
Reserve tokens for AI model usage.

See the [skill and command index](https://github.com/norandom/lesscode/blob/main/docs/commands.md)
for the phases, command outputs and next steps.

## Install globally for your user

Global here means available across projects for one OS account. Start a fresh agent session
after installation. No administrator access, shell profile changes or Git hooks are needed.

The [Lesscode installer](https://github.com/norandom/lesscode/blob/main/docs/install.md)
sets up the five bundled skills using PowerShell on Windows or Python
3.9+ on Linux and macOS. Check the locations your agent reads.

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

The installer adds missing skills and keeps matching copies.
If it reports a conflict, it stops before copying any skills. The
binary may already have been installed.

1. Move the folder named in the message to a backup outside the skills
   directory. Keep customizations and use separate backups for each profile.
2. Rerun the [installer](https://github.com/norandom/lesscode/blob/main/docs/install.md).
   If it names another conflict, repeat for that folder.
3. Check [project-local copies](#copy-the-skills-into-your-project)
   separately. [Verify all five skills in a fresh session](#verify-in-a-new-session)
   and review personal changes before restoring them.

## Copy the skills into your project

Download [lesscode-skills.zip](https://github.com/norandom/lesscode/releases/latest/download/lesscode-skills.zip)
and extract the entire archive including the hidden `.agents` folder.
From the extracted folder use Python 3.9+ and name one or more agents.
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
and stops on conflicts. Back up conflicting folders or ZIPs outside the destination before retrying.
It leaves global settings, hooks and project instructions alone.

For Claude Desktop run `python3 scripts/install-skills.py . claude-desktop` in the extracted
folder. Upload each ZIP separately in Claude's Skills settings and enable all five.
An uploaded skill gives instructions only. If the session lacks a terminal with project access,
run the checks locally and supply the receipts. Never infer a pass from the instructions.

## Brownfield onboarding

For an existing repository, the Lesscode installer offers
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
curl -fsSL https://github.com/norandom/lesscode/releases/latest/download/install.sh | LESSCODE_WITH_KIRO=only sh
```

On Windows x64, use PowerShell.

```powershell
$env:LESSCODE_WITH_KIRO = 'only'
try { Invoke-RestMethod https://github.com/norandom/lesscode/releases/latest/download/install.ps1 | Invoke-Expression } finally { Remove-Item Env:LESSCODE_WITH_KIRO }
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
verdict. Start with [inventory and reviewed discovery](https://github.com/norandom/lesscode/blob/main/docs/driver.md#reviewed-discovery)
for each of Python, TypeScript, JavaScript, Java and Rust. Recheck the
snapshot after a change. Name edges and candidate calls need independent
binding and execution evidence. Report structural gaps even when an
[observed check](https://github.com/norandom/lesscode/blob/main/docs/steps.md#reviewed-observations) verifies a particular
runtime path. A joint claim needs the integrated result for that path.
For a known test call, [trace its receiver](https://github.com/norandom/lesscode/blob/main/docs/driver.md#start-from-a-reviewed-test-call)
with the pinned snapshot, caller path and one-based call line. Confirm
the exact test entry and check both committed source selections.

### Find a Python responsibility

Suppose checkout calls `apply_discount` in `src/pricing.py`. From the
project root, inspect the inventory and request a reviewed search.

```sh
lesscode-core deconvolute inventory --root .
lesscode-core deconvolute discover --reviewed --lang python --root . \
  --source-root src --test-root tests --file src/pricing.py --function apply_discount
```

Look for `src/checkout.py` and `src/pricing.py` in `source_files`.
Check `tests`, `bindings`, `omissions` and `truncated`. A list of files
can still have `complete: false`. Resolve missing evidence before relying
on the result. Keep the snapshot and verify the actual test call.

### Why the files belong together

Suppose `checkout.py` calls `apply_discount` in `pricing.py`. Give the
[driver](https://github.com/norandom/lesscode/blob/main/docs/driver.md) both files in one invocation from the project root.

```sh
lesscode-core deconvolute measure-scope --lang python --root . --file src/checkout.py --file src/pricing.py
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
