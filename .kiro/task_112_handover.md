# Task 112 · Rust discovery probe

2026-12-12 after [111](task_111_handover.md). Foreground research, inline review.
[R220](../docs/research/2026-12-12/03-native-locations.md) records the Rust
example, controls and reproducible comparison. All 22 known sites had owners.
A source-root adjustment raised correct bindings from 13 to 16. The RD4
replay was identical. No changes to native code or specimen checkouts.

Review the [native boundary](specs/responsibility-discovery/research.md#native-boundary)
before another experiment. Check explicit module aliases and one package
export against shadowing, rebinding and ambiguous roots. Status remains
revise, requirements pending, no production tasks.

Linux without D: mount. Initially 280 GiB free on the workspace volume and
264 GiB on Docker storage. Removed the disposable lesscode-rd112 container
including its 309 MiB target and 81 MiB Cargo cache after verification.
Added 13,866 bytes under rd112. Retained the previous /tmp/rd110 inputs.
Rust 1.100.0 was available for the probe. Pinned toolchain and hosted CI
unverified. Local only. Earlier working tree entries untouched.
