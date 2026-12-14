# Task 166 · C extraction and C++ boundary

[R259](../docs/research/2026-12-14/18-compiler-derived-byte-order.md)
completed the next C and C++ qualification question on Linux. Clang's two
source expansions yielded matching models, with UNSAT for the clean
rewrite and SAT for narrowing. C++ reproduced the dictionary IDs 256,
256 and 0. Original and candidate passed zlib ordinary and 64-bit suites.
Native Windows and portable adoption remain open. No production pack changed.

The task-owned Linux scratch under ~/.cache/lesscode/sg27-task166 was
removed after archive verification and active-mount checks. Its peak
observed size was 414 MiB. Retained scripts, report and receipts occupy
about 28 KiB. Existing native/target (1.1 GiB) and ~/.cache/lesscode
baseline (403 MiB) retain their previous uses. The concurrent different-code
trial owns its separate scratch and cleanup. Local commit; hosted CI pending.
Continue directly through the remaining research streams per owner direction.
