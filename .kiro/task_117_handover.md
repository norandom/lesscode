# Task 117 · Global skill installation and command index

2026-12-12, after [116](task_116_handover.md). The user requested global
installation, a command guide and skills in the installer. Upgraded the
user's Linux CLI to the published 2.4.0, retained the earlier binary as
`~/.local/bin/lesscode-core.2.3.0` and refreshed license notices.
Verified all five signed ZIP skill trees byte for byte under each of
the four [personal destinations](../docs/agents.md#install-globally-for-your-user).
Codex, Mistral Vibe and OpenCode share a copy. Claude Code, ZCode and
Antigravity have separate copies. No client sessions or account uploads.

The [index](../docs/commands.md) covers five skills, all 33 core command
paths and five model commands. Compared the path sets against the Linux
release binaries and verified local links. The core packaging change
in 47a6e7c takes effect with a new release. Preserve the published
v2.4.0 tag and assets. The standalone ZIP remains available for projects.

Inline review. Ten pytest-xdist tests passed in the checkout and again
on the proposed skills ZIP. Shell and PowerShell 7 smoke tests in a
Linux container used local fixture archives, simulated downloads and a
stand-in executable. Both copied all skill trees into isolated homes and
respected LESSCODE_WITH_SKILLS=0. Native Windows installer behavior and
interactive client discovery remain untested. Check hosted correctness
on the final main commit before the next release.

No D: mount. Workspace had 279 GiB free and Docker storage 242 GiB.
The disposable containers lesscode-v24 and lesscode-skills24 can be
removed after testing. Retain the 47 MiB of local release material
at /tmp/lc24-package for verification and the evidence listed in 116.

## Packaging follow-up

The [first manual build](https://github.com/norandom/lesscode/actions/runs/49007696158)
failed during Windows packaging after the binaries compiled. Git Bash tar
could not enter the drive-qualified staging path with -C. The workflow now
changes directory in the shell before extracting on standard input and
disables automatic CRLF conversion for that archive. The staged skill trees
and installer matched the checkout in a local replay. Verify the replacement
manual build before tagging.
