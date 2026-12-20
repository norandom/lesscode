# Language support and limits

Lesscode 3.0 supports Python, JavaScript, TypeScript, Java and Rust.
Structural analysis runs without a project runtime. Running tests
requires your project's own build and test tools. In mixed projects,
measure related files together per language and verify each boundary
separately. For JavaScript, supply the
[review root and snapshot](driver.md#reviewed-discovery).

## What Lesscode 3.0 checks

- All five languages share [reviewed discovery](driver.md#reviewed-discovery).
  A known [test call](driver.md#start-from-a-reviewed-test-call)
  can anchor the same selection of sources on both revisions.
- [Observed steps](steps.md#reviewed-observations) compare ordered
  effects, including state changes before an error. Incomplete evidence
  stays available for inspection and blocks recording and guard approval.
- The [release checks](../.kiro/specs/unified-language-support/verification/release/README.md)
  covered one original project per language and a JavaScript-to-TypeScript
  integration. They verified protected repairs and fresh replay. Broad
  searches can still be incomplete.

## Support by command

| You want to know | Command | Works on |
| --- | --- | --- |
| Which components and languages are present? | [`deconvolute inventory`](driver.md#reviewed-discovery) | All five, with exclusions and support reported per component |
| How much smaller is this rewrite? | `deconvolute density` | All five |
| Where does this file decide behaviour and write state? | `deconvolute analyze` | All five |
| Which callers, helpers and tests should I inspect for one function? | [`deconvolute discover`](driver.md#reviewed-discovery) | All five with `--reviewed` within the [inventory limits](driver.md#reviewed-discovery) |
| Which functions call each other across files? | `deconvolute measure-scope` | All five |
| Do two versions of a piece of behaviour differ inside stated ranges? | `deconvolute bound-check` | Any language with your expressions, commands and an SMT solver |
| Which small faults can be planted in this file? | `deconvolute mutate` | All five |
| Which of those faults do my tests catch? | `deconvolute run` | All five with project commands and required review inputs |
| After this small change, do my tests still pass and still catch planted faults as often as before? | `step check`, with `step plan`, `pin`, `record`, `guard` | All five in Git with [reviewed observations](steps.md#reviewed-observations) and a project worker |
| Is this language pack fit for use? | `deconvolute admit-pack` | any pack for a compiled-in grammar |
| Are my files still within their agreed size ceilings? | `budgets` | Rust only |
| Can a push be stopped when those ceilings are broken? | `deconvolute install-hook` | a Git repository with a budgets file (Rust only) |

## Where commands run

`deconvolute run`, `step plan`, `step pin` and `step check` execute project
commands in copies of the source tree. Choose a separate work directory.
It cannot contain the source or sit inside it.
`deconvolute bound-check` runs the specified solver and commands directly
in a new output directory without copying the tree.

`step check` writes evidence and a verdict. `step record` writes to the
ledger. The hook installers change Git hooks. With `--out`, an existing
output file will be overwritten, even inside your source tree.

## What is not checked

- An accepted step passed the declared tests and preserved sensitivity
  to planted faults in the functions checked. It cannot prove equivalent
  behavior. See [limits of step checks](steps.md#what-no-command-checks).
- Lesscode can alter a condition, remove a failure signal or state write,
  swap adjacent checks or change a call argument. It does not test every
  possible mistake, such as dropping a list element or a chained call.
- A fault that fails to compile counts as `invalid`. It tells you nothing
  about your tests but still costs a build. In the trials each fault took
  under a second for a Python file, several seconds for Java and five to
  twenty seconds for Rust. Your build and test times determine the cost.
- Give each copy its own build outputs. For Cargo with a global target
  directory, set `"env": {"CARGO_TARGET_DIR": "target"}` in the
  [run configuration](driver.md#run-configuration). Shared outputs can
  cause workers to run each other's builds and invalidate the result.
- The release trials covered one behavior per project. Check your own
  framework and dialect. A new language needs a compiled grammar and
  [a pack](driver.md#language-packs) that `admit-pack` accepts.
- The Rust budget check reads working tree files. They may differ from
  the commits being pushed. [Choose a hook](adoption.md#what-to-run-before-a-push)
  based on which checks you need.

## How language support works

The [structural driver](../native/src/adapters/driver/) uses Tree-sitter
grammars and [language packs](../native/packs/) to identify decisions,
writes and calls. The [registry](../native/src/adapters/driver/registry.rs)
binds the packs to the binary. A pack describes syntax. To follow an
import to the right implementation, Lesscode also needs the project's
build inputs and [reviewed discovery](driver.md#reviewed-discovery).
An [observed step](steps.md#reviewed-observations) compares effects
using the project's own toolchain.

To add a language, compile its grammar into the engine, register a pack
and run `deconvolute admit-pack` against [control cases](driver.md#language-packs).
Check discovery and execution separately. Use a project with a real test,
two plausible providers and a fault the test should catch. Require a gap
when the provider is ambiguous. See the [five-language design](../.kiro/specs/unified-language-support/design.md)
and [release checks](../.kiro/specs/unified-language-support/verification/release/README.md)
for the full criteria.

## Research commands

`prepare`, `compare`, `admission`, `surface` and `regenerate` use frozen
manifests, recorded evidence and per-example setup. Start with the
[paired comparison](reports/native-core-readiness.md). For regeneration,
`lesscode-model` sends prompts to the [endpoint you configure](model-endpoint.md).

[Lesscode documentation](README.md)
