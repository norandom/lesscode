# Group 345 · Main branch verification · 2026-12-19

Pushed 7e67ed28 to main. [Run 50465206220](https://github.com/norandom/lesscode/actions/runs/50465206220)
passed Linux Dagger, Ubuntu ARM and both macOS jobs. Two jobs failed.

- Native core windows-2025 failed
  `adapters::capabilities::tests::registry_matches_the_binary_and_its_locks`.
  Reproduced on CRLF. fbe12f40 checks exact name and version within
  one TOML package table. Both line endings passed, a wrong version
  failed, and lint, format and 157-file budgets passed. Restored two
  omitted include fixtures to the lint archive before the successful run.
- Step guard refused a changed test file. [Renewal evidence](specs/surface-import-reduction/fault-evidence.md)
  matched the previous classifications and reproduced the full tree.
  The accepted ledger was idempotent and guard accepted committed
  d2222e8a. No overrides. No separate checkout. The bare object store
  and temporary index used the existing checkout for source access.

The owner authorized only qualified release tags. The current manifest
already has v2.5.1. Hold the next major for B–D and qualification.
[Group 346](task_346_handover.md) opened B during these checks.

Entry storage measured 229 GiB free, 14,600,156 KiB in native/target,
15,990,076 KiB in the shared Dagger engine and 1,868,140 KiB retained
under ~/.cache/lesscode. The new ci345-evidence directory adds 416 KiB
for logs, controls and reproducible receipts. The disposable ci345.GPpLYU
directory and worker were shared with the 2.1 verification to reuse the
locked compiler cache. Stopped the verified worker and removed its 7,523,868 KiB scratch after
ownership, path, process and mount checks. Both filesystems returned to
229 GiB free. The native target remained unchanged. Verify the combined main
push on all six hosted jobs.
