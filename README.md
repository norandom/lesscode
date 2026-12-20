# Lesscode

Before you remove duplicate code, ask your coding agent which tests
protect it. Lesscode checks whether those tests catch deliberate mistakes
and measures how much code the rewrite removes.

[Python, JavaScript, TypeScript, Java and Rust](docs/support.md) · [Documentation](docs/README.md)

## Quickstart

Use your usual coding agent and a Git project with tests you can run.
You don't need a separate model or API key for Lesscode.

### Install

Run the installer on the machine where your agent works. It installs
`lesscode-core` and five agent skills for your account.

#### Linux or macOS

The skills need Python 3.9+. On Linux, the binary needs glibc 2.39+.

```sh
curl -fsSL https://github.com/norandom/lesscode/releases/download/v3.0.0/install.sh |
  LESSCODE_VERSION=3.0.0 LESSCODE_WITH_MODEL=0 LESSCODE_WITH_KIRO=0 sh
export PATH="$HOME/.local/bin:$PATH"
lesscode-core --version
```

#### Windows PowerShell

```powershell
$env:LESSCODE_VERSION = '3.0.0'
$env:LESSCODE_WITH_MODEL = '0'
$env:LESSCODE_WITH_KIRO = '0'
$env:LESSCODE_ADD_TO_PATH = '1'
Invoke-RestMethod https://github.com/norandom/lesscode/releases/download/v3.0.0/install.ps1 | Invoke-Expression
```

### Try it in your project

Open a fresh agent session in your project. In its terminal, run
`lesscode-core --version` and expect `lesscode-core 3.0.0`.

In Codex, paste this prompt. In Claude Code, use `/lesscode-discovery`.
Replace checkout discounts with a behavior you know.

```text
$lesscode-discovery Trace how checkout applies a discount code.
Use lesscode-core to inventory the project. Follow one test through
the code that calculates the total. What if the code has expired?
Show me the test, the files and any gaps. Don't edit anything.
```

Look for the rule that handles expiry and a test that would catch a
mistake. If the test is missing, [add it before simplifying](docs/first-change.md).

[Installation help](docs/install.md) · [Agent setup](docs/agents.md) · [Trial results](docs/results.md)

[![DOI](https://zenodo.org/badge/1440672292.svg)](https://doi.org/10.5281/zenodo.23958363)
[![Release](https://img.shields.io/badge/release-v3.0.0-blue)](https://github.com/norandom/lesscode/releases/tag/v3.0.0)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
