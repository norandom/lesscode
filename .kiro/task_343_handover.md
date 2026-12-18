# Group 343 · Verify both protected changes · 2026-12-18

[R414](../docs/research/2026-12-18/83-native-protection.md) tested
[H-ULS-343](../docs/research/2026-12-18/uls-native-protection/protocol.md)
on 4f8f4934. Twelve native runs, 30 invocations, two stable equivalent
arms and two divergent provider pairs. Both protected repairs restored
the reference results. The external verifier rejected 52 adverse
cases. Neither native repair receipt identified its refusal and retry.
Stop reconstructing history outside the reader for acceptance. B and C
remain blocked under the [parent gates](specs/unified-language-support/prototype-gate.md#production-group-gates).
Take the independent [reader control](task_344_handover.md) next.

Storage at entry was 228 GiB free on both filesystems, 14,600,156 KiB
native/target, 2,866,956 KiB ~/.cache/lesscode and 16,605,392 KiB in
the shared Dagger engine. Removed uls-native-343.IILsBE (52,768 KiB)
and the [342 dependencies](task_342_handover.md) under ~/.cache/lesscode
after verifying location, ownership, active users and mounts. The cache
then held 2,460,640 KiB. Retained the 18,196-byte archive. No push.
