# Lesscode

<a name="citation"></a><a name="license"></a>[![DOI](https://zenodo.org/badge/1440672292.svg)](https://doi.org/10.5281/zenodo.23958363)
[![Release](https://img.shields.io/github/v/release/norandom/lesscode)](https://github.com/norandom/lesscode/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/norandom/lesscode/blob/main/LICENSE)

![Before: a tired developer eats a plate of spaghetti labelled with nested loops and conditions. After lesscode: the same developer, cheerful, with a bowl of vegetables labelled with single statements.](docs/images/before-after-lesscode.png)

<a name="how-it-works"></a><a name="what-lesscode-30-checks"></a>Lesscode helps your coding agent find gaps in tests before simplifying code, then measures what the rewrite removed.

<a name="documentation"></a>[Python, JavaScript, TypeScript, Java and Rust](https://github.com/norandom/lesscode/blob/main/docs/support.md) · [Documentation](https://github.com/norandom/lesscode/blob/main/docs/README.md) · [Worked example](https://github.com/norandom/lesscode/blob/main/docs/first-change.md)

## Quickstart

### Install

<a name="install-the-cli"></a>Choose your platform for the [latest release](https://github.com/norandom/lesscode/releases/latest) with five agent skills. No extra model or API key needed.

<details><summary><a name="linux-or-macos"></a>Linux or macOS</summary>

The skills need Python 3.9+. On Linux, the binary needs glibc 2.39+.

```sh
curl -fsSL https://github.com/norandom/lesscode/releases/latest/download/install.sh |
  LESSCODE_VERSION=latest LESSCODE_WITH_MODEL=0 LESSCODE_WITH_KIRO=0 sh
export PATH="$HOME/.local/bin:$PATH"
lesscode-core --version
```

</details>

<details><summary><a name="windows-powershell"></a>Windows PowerShell</summary>

```powershell
$env:LESSCODE_VERSION = 'latest'
$env:LESSCODE_WITH_MODEL = '0'
$env:LESSCODE_WITH_KIRO = '0'
$env:LESSCODE_ADD_TO_PATH = '1'
Invoke-RestMethod https://github.com/norandom/lesscode/releases/latest/download/install.ps1 | Invoke-Expression
```

Open a new terminal so it picks up the updated `PATH`.

</details>

<a name="installation-options"></a><a name="build-from-source"></a><a name="add-the-five-agent-skills"></a>
<a name="optional-llm-setup"></a><a name="do-i-need-a-model-api"></a>[Installation guide](https://github.com/norandom/lesscode/blob/main/docs/install.md) · [Check or update skills](https://github.com/norandom/lesscode/blob/main/docs/agents.md#back-up-and-update-the-skills) · [Optional LLM setup](https://github.com/norandom/lesscode/blob/main/docs/install.md#optional-llm-setup)

### Try it in your project

<a name="onboarding-an-existing-codebase"></a>Open a fresh agent session in your project. Run `lesscode-core --version` in its terminal, then adapt this Codex prompt. In Claude Code, use `/lesscode-discovery`.

```text
$lesscode-discovery Trace how checkout applies a discount code.
Which test checks that expired coupons are rejected? Show me the
test, the code it exercises and any gaps. Don't edit files.
```

If the agent finds the rule but no test, [add it before simplifying](https://github.com/norandom/lesscode/blob/main/docs/first-change.md#test-the-missing-case).

<a name="how-much-smaller-does-the-code-get"></a><a name="evidence"></a>[Five measured rewrites](https://github.com/norandom/lesscode/blob/main/docs/results.md) removed 5.6% to 18.8% of syntax tree leaves. All five were rated `marginal`.

<a name="what-you-can-do-with-it-today"></a><a name="what-is-not-checked"></a><a name="try-it-on-one-change"></a>
<a name="1-measure-the-reduction"></a><a name="2-list-the-write-sites"></a><a name="3-see-which-faults-your-tests-catch"></a>
<a name="4-hold-files-to-size-ceilings-rust-only-so-far"></a><a name="5-stop-a-push-that-breaks-the-ceilings"></a><a name="6-refactor-in-checked-steps"></a>
<a name="what-should-run-before-every-push"></a><a name="try-it-with-one-reviewer-first"></a><a name="where-the-project-is-going"></a>[Commands and limits](https://github.com/norandom/lesscode/blob/main/docs/support.md#support-by-command) · [CLI examples](https://github.com/norandom/lesscode/blob/main/docs/cli-examples.md) · [Trial evidence](https://github.com/norandom/lesscode/blob/main/docs/evidence/README.md) · [Team adoption](https://github.com/norandom/lesscode/blob/main/docs/adoption.md)
