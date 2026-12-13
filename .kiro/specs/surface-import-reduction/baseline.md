# Import reduction baseline

## Environment and revision

The approved base is `7581b4c75cc92e7c1b2d7c26bef484ffd96fe550` on
`main`. Its native tree matches the [protected revision](../../task_135_handover.md).
A local clone reproduced 24 apparent changes on checkout. For those paths
only, the clone's private Git attributes disable text conversion. The
original checkout and its evidence files remain untouched.

On 2026-12-13 the Linux home filesystem had 257 GiB free. No D: mount
was available. Existing outputs included a 1.1 GiB native target and
179 MiB in the Lesscode cache. The external working directory is
`~/.cache/lesscode/import-reduction/`. Each worker builds in its own copy.

The network-isolated container uses Rust 1.98.1 on Debian Bookworm,
cargo-nextest 0.9.152 and the locked dependencies. The host runs
lesscode-core 2.5.1 and Kiro CLI 1.1.0. Kiro configuration and the full
check are in `config.txt` and `kiro.txt` in the external working directory.
The check exited 1 with 580 errors and 895 warnings. It measured 627 of
631 selected files. Four failed to parse. The existing `scan_imports`
findings are cyclomatic complexity 14 and nesting depth 6.
