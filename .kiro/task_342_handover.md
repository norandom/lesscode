# Group 342 · Original workers and native mutation selection · 2026-12-18

Independent feasibility work while [A](task_341_handover.md) was in
verification. [R413](../docs/research/2026-12-18/82-native-attempts.md)
and [its protocol](../docs/research/2026-12-18/uls-native-attempts/protocol.md)
tested two native runs on acdc445b. The six invocations contained 18
observed calls. Both faults were killed and 36 adverse inputs refused.
Baseline restoration alone gives no protected repair evidence.
Continue to the [protected input check](task_343_handover.md).
No B production, phase change, new dependency or push.

Storage at entry was 228 GiB free on home and 229 GiB on Docker,
14,602,624 KiB in native/target and 2,454,884 KiB in ~/.cache/lesscode.
The 406,424 KiB disposable uls-native-342.4TiFRI tree under that cache
held both installed runtimes and originals. Retained it for read-only
tool use by 343. Removed after that run and ownership, mount and
active process checks. The archived results add 10,724 bytes.
