# Install Lesscode 3.0

Follow the [install commands for your platform](../README.md#install).
The installer verifies the archive digest and installs the CLI and skills
for your user account. You don't need administrator privileges.

## Check the installation

In a fresh agent terminal, run `lesscode-core --version`. Expect
`lesscode-core 3.0.0`. Then [check all five skills](agents.md#verify-in-a-new-session).

- On Linux and macOS the quickstart sets `PATH` for one shell. Add
  `export PATH="$HOME/.local/bin:$PATH"` to your shell profile if needed.
  Without Python 3.9+ the installer skips the skills. Install Python and retry.
- On Windows, open a new terminal to pick up the user `PATH` change.
  PowerShell installs the skills without Python.
- If the CLI works but a skill is missing, check your
  [agent's installation directory](agents.md#install-globally-for-your-user).
  For conflicts, [back up the named directory](agents.md#back-up-and-update-the-skills)
  and run the installer again. A binary update can succeed even if skill
  installation stops.

[Try your first prompt](../README.md#try-it-in-your-project).

## Optional LLM setup

Your agent uses its own model. You can ignore a missing model settings
message for discovery and checked refactors.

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
   See [guided setup](model-endpoint.md#guided-setup) for details.

## Installation options

| Platform | Release archive | Default install directory |
| --- | --- | --- |
| Linux x86_64 | `lesscode-core-x86_64-unknown-linux-gnu.tar.gz` | `~/.local/bin` |
| Linux aarch64 | `lesscode-core-aarch64-unknown-linux-gnu.tar.gz` | `~/.local/bin` |
| macOS Apple Silicon | `lesscode-core-aarch64-apple-darwin.tar.gz` | `~/.local/bin` |
| macOS Intel | `lesscode-core-x86_64-apple-darwin.tar.gz` | `~/.local/bin` |
| Windows x86_64 | `lesscode-core-x86_64-pc-windows-msvc.zip` | `%LOCALAPPDATA%\Programs\lesscode-core\bin` |

Set these environment variables before running the installer.

- `LESSCODE_VERSION=3.0.0` pins the installer to the version used in this guide.
- `LESSCODE_INSTALL_DIR=/some/dir` changes the target directory.
- `LESSCODE_ADD_TO_PATH=1` (Windows only) appends the directory to your user
  `PATH`. The quickstart enables it. Without it the script leaves `PATH` alone.
  On Linux and macOS the script never edits shell profiles.
- `LESSCODE_WITH_SKILLS=0` skips the per-user skill installation.
- `LESSCODE_WITH_MODEL=1` installs the model helper without prompts. Set it
  to `0` to skip the helper. By default an interactive installation with setup support
  installs the helper and offers [model setup](model-endpoint.md#guided-setup).
  CI and noninteractive installs skip the menu.
- For [OpenIDEA kiro-cli](agents.md#brownfield-onboarding), use
  `LESSCODE_WITH_KIRO=1` during installation, `only` to add it separately
  or `0` to skip it.

The Linux binaries are built on Ubuntu 24.04 and need glibc 2.39 or newer. On
systems without a compatible binary, build from source. You can
also download an archive and its `.sha256` file by hand from the
[releases page](https://github.com/norandom/lesscode/releases/tag/v3.0.0). Each
archive contains the binary, the license and the third-party notices.

See [release signing](release-signing.md#verify-a-download) to verify
the archive signature, installer checksums and GitHub build provenance.

### Build from source

The tool itself is written in Rust, whatever language you use it on. To build
it you need Rust 1.98.1 and a C compiler. [native/README.md](../native/README.md) lists
the per-platform prerequisites.

```sh
cargo +1.98.1 build --release --locked --manifest-path native/Cargo.toml
```

The binary is written to `native/target/release/lesscode-core`
(`lesscode-core.exe` on Windows), or under `CARGO_TARGET_DIR` if you set it.

[Lesscode documentation](README.md)
