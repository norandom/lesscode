# Task 121 · v2.5.0 and Windows installation

2026-12-12, after [120](task_120_handover.md). Pushed main and the annotated
[v2.5.0 tag](https://github.com/norandom/lesscode/tree/v2.5.0) at
f4bbf2d14f442c37fae0daa9d6fb0b1d7396d31c. The Windows installer uses built-in
PowerShell for personal skills and guided model setup. No Python required
on Windows for either. Linux and macOS still use Python for these helpers.

All six [correctness jobs](https://github.com/norandom/lesscode/actions/runs/49014651006)
passed on the tagged commit, including the PowerShell installation smoke test
with Python absent from PATH. Inline review. The local PowerShell 7 terminal
test used a simulated model helper for arrow navigation, hidden key input,
reasoning changes and rejected responses. The extracted ZIP passed 23 tests.
All five [release builds](https://github.com/norandom/lesscode/actions/runs/49015701992)
passed. All 13 bundled files matched the repository in each core archive.
The unsigned Linux x86-64 binary reported 2.5.0.

## Publication

The [release](https://github.com/norandom/lesscode/releases/tag/v2.5.0)
was published after approval. Verified the signed manifest, sidecars,
11 signatures and GitHub attestations. The downloaded skills ZIP passed
23 tests. The Linux installer worked with isolated paths and local downloads.

## Storage

Native Linux, no D: mount. Workspace had 279 GiB free and Docker storage
240 GiB. Reused the existing Dagger cache and an isolated Python container
named lc25 for verification. Removed the container and unsigned build copies. Retained 39 MiB of signed release assets under /tmp/lc25/release.
