# Task 109 · Agent installation and scope guidance

2026-12-12, following [task 108](task_108_handover.md). One foreground task on main.
The owner requested the clients supported by the adjacent mmhmem checkout and an assessment
of how to use Lesscode effectively.

[Agent setup](../docs/agents.md) covers the seven clients, project paths, desktop uploads,
a first prompt and choosing a goal. The five skills now start from a responsibility.
The installer copies the workflows and the release job packages them for signing.
No client settings, remote releases or native code were changed.

## Evidence and limits

- Extracted the staged Git archive in a Python 3.12 Docker container and ran
  `python -m pytest -n 4 -q tests` with the locked dependencies. Eight tests passed.
  Also exercised all seven arguments together, checked shell syntax and ran
  `git diff --cached --check`. Review was inline.
- The assessment draws on R93, R173, R188, the proxy routing trial and the driver's cache
  rules linked from the guide. No new efficacy trial was performed.
- Native Linux host, no D: mount, 280 GiB free on the workspace volume. No native build,
  target directory or new experimental evidence. Retained the unsigned 43,638-byte
  `dist/lesscode-skills.zip` locally for use before release.
- The 24 existing Git status entries under .runs and the regenerator turns were byte-identical
  to the index despite text attributes. Left untouched.
- Local only. Live client discovery, Windows PowerShell, hosted CI and release signing remain
  unverified. Next, smoke-test the read-only prompt in each live client and compare the scope
  it selects against a known cross-file case before claiming client validation.
