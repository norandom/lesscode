# Task 124 · Lesscode v2.5.1

2026-12-12, after [123](task_123_handover.md). Pushed main and the annotated
[v2.5.1 tag](https://github.com/norandom/lesscode/tree/v2.5.1) at
`76890830abe69f37a96ed3710e2fd0a8f8988c77`. See [changes](../docs/releases/2.5.1.md).
The [native checks](https://github.com/norandom/lesscode/actions/runs/49025928859)
passed all six jobs including Windows setup without Python. On the first
Windows attempt, the browser process observation at report_set_pdf.rs:530
failed. Retrying Windows on the same commit passed. No test changed.

The candidate passed 23 installer tests and the index check for 42 commands.
All five [release builds](https://github.com/norandom/lesscode/actions/runs/49027517103)
matched the source for 14 bundled files apiece. Linux x64 reported 2.5.1.
Verified opt-out, repeated installs, corrupt Kiro archive rejection and
preservation of another kiro-cli using the real OpenIDEA 1.1.0 binary.

No D: mount. Workspace had 273 GiB free before release. No local Rust build.
[Published release](https://github.com/norandom/lesscode/releases/tag/v2.5.1)
has 26 assets. Verified the signed checksum manifest, sidecars, archive signatures
and all 11 GitHub attestations. Both installers and the five core bundles
matched the expected sources. All 23 tests passed on the published skills ZIP.
Removed the temporary container and unsigned builds. Retained 39 MiB of
published downloads under /tmp/lc251/release for verification.
