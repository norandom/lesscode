# R351 · Clean TypeScript export control

H-ULS-269 · 2026-12-18 UTC · One B-group decision for criteria 4.1–2 and 4.4–6. R350's second compile failed because generated `dist` declarations became compiler inputs. The changed procedure uses the package's own clean script before each compile. Keep the same pinned complete R347 TypeScript source tarball, lockfile, compiler and actual Queue test.

Install once from the lockfile in a disposable copy. Clean, compile and run the actual Queue test with a read-only require hook that logs the emitted barrel, Queue and PriorityQueue hashes and whether the barrel's Queue export equals each loaded constructor. Then change only the source barrel's Queue export to PriorityQueue. Clean, compile and run the same test and hook again. Both compiler exits must be zero. Preserve both original declarations, test failures and file hashes. An unchanged constructor identity or test behavior rejects the binding hypothesis.

At most one install, two clean-builds and two test commands, 8 minutes total, 2 CPUs, 2 GiB and 2 GiB scratch. No production edit or new project dependency. One apparatus correction. Stop the binding claim on a failed build, absent loaded identity, test not run, or source-to-emit mismatch. Preserve negative results and distinguish this specimen's CommonJS binding from general TypeScript coverage.
