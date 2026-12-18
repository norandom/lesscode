# R346 · Generate the early comparison

H-ULS-264 · 2026-12-18 · Continuation of the approved A–D bundle.
Use the same Java source, target toolchain and build directory as
R345. Add a marker after each Java operation outcome and before its
state read. The marker must be inert during reference extraction.
After extracting the independent reference, substitute a check for
the expected outcome of that case. Keep expected-exception state
reads. Require the generated code to parse and the checked code to
compile and pass on the unmodified source. The two exact archived
mutant hashes must still be detected before their state reads.

At most one incremental Rust build of 420 seconds, ten Java commands
of 30 seconds, two CPUs, 2 GiB and 4 GiB scratch. One diagnosed
apparatus correction. Stop on a changed specimen, unsupported parse,
wrong reference, false positive or deadline. Keep R345 receipts and
old generator output intact. Compare emitted code and calls for all
five targets without rerunning prior adverse controls. No installed
or production claim.
