# H-ULS-340 · Hosted qualification with both consumer locks

Frozen before publication on 2026-12-18 CET. The owner approved a
distinct corrected candidate and the full hosted workflow. The
[previous attempt](../80-hosted-selection.md) stays failed. This checks
[Groups A and D](../../../../.kiro/specs/unified-language-support/prototype-gate.md#production-group-gates)
including migration and platform obligations 9.4 and 9.5.

Test fee0dd31fffb0dffd85de1075942096223571aad on
verify/uls-r407-locks-20261218. Its parent is
b7a897bc75fb4ff0823e0fdce41fc4fb8d24cb3d. Apply only the
[prepared delta](../uls-hosted-selection/consumer-locks.diff.xz).
Require the two consumer locks to contain the native grammar pin
without upgrades. No source, workflow, threshold or runner changes.

The two corrected locks should unblock all seven Cargo checks with
unchanged native behavior. Require all six jobs green, five archives
with matching revision and digest, every exported exit zero, and the
same named controls, two committed repairs, 12 record refusals and
eight guard refusals as R411. Confirm the seven affected checks
individually. Reject on any failure. Missing evidence withholds the
corresponding claim.

One Native core correctness dispatch. Retain the 15 minute guard and
30 minute native job limits. Check for an existing run before any
transport recovery. No test rerun after a negative result. At most
2 GiB of downloaded artifacts under the Linux Lesscode cache. No
production dependency adoption, merge, main push or release.
