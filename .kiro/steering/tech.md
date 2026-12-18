# Technology Direction

## Language support · 2026-12-16

Keep the native Rust engine, ast-grep and Tree-sitter. Use the
[current inventory and proposed boundaries](../specs/unified-language-support/alignment.md)
for the alignment work. Structural packs, semantic resolution, target
execution and solver coverage each require their own evidence. The
older runtime profile names below do not establish which commands
invoke them today. New dependencies still require a decision and a
bounded real-code prototype.

On 2026-12-18 the owner [approved the pinned grammar](../specs/unified-language-support/remaining-work.md#javascript-dependency-decision)
for Group A. Use tree-sitter-javascript 0.25.0 through the existing
ast-grep-language 0.51.0 feature. Keep the native, model and optimizer
lockfiles aligned. This approval covers no new runtime or observer.

## Historical adapter boundary — 2026-11-09

The native Rust substrate (`lesscode-core`) is the sole production and reference engine, superseding the historical Python baseline (`src/lesscode_baseline/`), which is formally retired per owner instruction (2026-11-09) and preserved at commit `fd0b5b9` (indexed in `docs/archive/preserved-python-baseline.md`).

The native controller executes specimen semantics through explicitly counted target-runtime adapters across Python (`pytest-v1`), TypeScript (`ts-node-v1`), Java (`java-junit-v1`), and Rust (`rust-nextest-v1`).
Runtime necessity is not apparatus failure; moving adapters into strings is not compression.
New parsers/runtime instrumentation require a repository-level dependency decision
and a bounded real-code prototype. No blanket zero-new-crates rule precludes
evaluating the earlier R27 reuse candidates. Existing lockfiles remain unchanged.


Owner clarification, 2026-11-02: keep Lesscode and coding-agent runtime work on
native Windows. WSL is for deployment testing and CI, not a replacement development
runtime. Cairn may be deployed there as an HTTP test service; Windows clients use
its API. Do not require a WSL model CLI merely to access the server. See
[R13](../../docs/research/2026-11-02/13-windows-client-cairn-api.md).

Install Rust command-line tools through Cargo (owner preference, 2026-11-01),
pin the crate version and toolchain and use `--locked` where supported. Record
the exact command, resolved lockfile, executable hash, tool versions, source
identities, scope/configuration and raw outcomes for reproducible experiments.
Do not silently replace an analyzer or change metric definitions after a trial.

Current direction (2026-11-01): a native compiled capability-compression core with a skill, targeting Python and TypeScript source. Rust is selected in the approved capability-compression-core design; see `docs/reports/native-compression-direction.md`. Use one library/CLI package and the ast-grep/tree-sitter substrate. Do not port the Python evaluator wholesale. MCP, generic rewrite engines and solver integration are removed from active delivery; do not pre-build extension interfaces. Java is outside this pilot.

The historical Python baseline is retired from the active tree and permanently preserved in Git history at commit `fd0b5b9` (see `docs/archive/preserved-python-baseline.md`). Python remains supported as an external target-project specimen runtime (for executing target Python test suites), alongside Node.js, Java, and Rust. Target-project runtimes and tests remain necessary. Hardware/performance benchmarking and byte/gzip benefit metrics are excluded; execution bounds and platform correctness remain relevant.

Use uv/uvx for Python development commands and setup. On Windows invoke uv.exe/uvx.exe directly to avoid local PowerShell function wrappers. Select the pinned interpreter explicitly; never invoke or install Windows Store Python. Existing evaluator subprocesses use recorded, absolute pinned runtime bindings. For the current validation environment: uv.exe run --no-project --no-python-downloads --python .venv-task11/Scripts/python.exe python -m unittest discover -q, with PYTHONPATH set to resolved src. Save multiline Python as a script instead of piping it through a shell wrapper.

Owner instruction, 2026-11-07: run commands on Windows through PowerShell; do not use cmd.exe. Test suites use the pinned parallel runners from [docs/testing.md](../../docs/testing.md): cargo-nextest for the native Rust core (cargo +1.98.1 install --locked cargo-nextest --version 0.9.143; keep the separate doctest command) and pytest-xdist for the Python suites (pinned in the pyproject test group). Research runs whose attribution must be deterministic stay serial. Native CI and cross-platform verification use the repository's existing Dagger pipeline in `.dagger/` (see [docs/ci-validation.md](../../docs/ci-validation.md)); WSL serves only as Dagger's Linux build/CI environment — never execute development-task code in WSL.

The approved baseline pins CPython 3.12.10, Node 24.22.1, Lizard 1.17.31 and jscpd 4.0.5. Exact transitive locks, real analyzer probes and native Windows/Linux/macOS validation passed for runtime revision 778e46258dbca42d5b07191a4f011b2cb858fb61 (run 41198054658). Task 7.4 was independently approved and the final feature gate returned GO; see the baseline validation.md. ast-grep belongs to later structural rewrites; Radon and mutation engines are not baseline runtime dependencies. Use declared repository-native and independent checks, with optional supplied coverage/mutation evidence. Verify dependency licenses and retain applicable source notices, including original CRLF bytes where hash-named.

Unavailable metrics must remain unavailable, never zero. Different analyzers' complexity definitions are not interchangeable. AST similarity does not establish behavioral equivalence. Fix the measurement scope, exclusions and configuration within each experiment.

Keep evaluation tests and configuration outside the rewrite workspace. Record their hashes. A separate process and hashes detect accidental tampering; adversarial enforcement requires externally controlled CI or OS permissions. The rewriting agent must not weaken tests, thresholds or exclusions.

Preserve user changes. Inspect commands before executing untrusted repository workloads, use isolated workspaces and timeouts, and avoid blanket reset/clean operations.
