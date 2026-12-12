# Task 123 · OpenIDEA Kiro and brownfield onboarding

2026-12-12, after [122](task_122_handover.md). The [survey steering push](https://github.com/norandom/lesscode/actions/runs/49023569755)
passed six jobs. Added an opt-in install of the OpenIDEA v1.1.0 CLI on
four supported platforms. The [onboarding guide](../docs/agents.md#brownfield-onboarding)
and skills record coverage before edits and compare against a fixed revision.
This is separate from the existing project-local spec hook. No baseline written
in Lesscode. Updated the four personal skill destinations without replacing
local edits. No change to the OpenIDEA repository.

Verified all four pinned release hashes, installed and ran the real Linux binary
in isolation and tested Windows extraction with PowerShell 7 under Linux.
Tested opt-out, repeat installs, alternate names on conflicts, corrupted downloads,
23 packaged installer tests, five skill validators and the command index.
The full onboarding check measured 618 of 622 selected files and could not parse
four experimental Rust templates. Against v2.4.0, six blocking findings were
in scripts/install-skills.py and scripts/lesscode-setup.py. Existing findings
remain open. Findings are separate from CI status.

No D: mount, 275 GiB workspace free. Removed disposable test container lc123.
The published Lesscode v2.5.0 installer predates these changes.
