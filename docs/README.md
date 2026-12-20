# Lesscode 3.0 documentation

[Quickstart](../README.md#quickstart) · [Latest release](https://github.com/norandom/lesscode/releases/latest) · [3.0 release notes](releases/3.0.0.md)

## Set up Lesscode

- [Install the CLI and skills](install.md), [verify a download](release-signing.md#verify-a-download) or [build from source](install.md#build-from-source).
- [Choose an agent](agents.md#install-globally-for-your-user), [install skills in one project](agents.md#copy-the-skills-into-your-project) or [resolve a skill conflict](agents.md#back-up-and-update-the-skills).
- [Check language support and limits](support.md) for your project.
- [Configure an optional model](install.md#optional-llm-setup) for generation.

## Make a change

- [Walk through a first change with your agent](first-change.md) or [try the CLI examples](cli-examples.md).
- [Find a skill or command](commands.md) and see what it returns.
- [Trace callers and tests](driver.md#reviewed-discovery) and [run fault tests](driver.md#run-configuration).
- [Protect a behavior](steps.md#protect-what-you-will-change-step-protect) and [check a refactor](steps.md).
- [Simplify shared state](state-refactoring.md) with [worked examples](examples/README.md).

## Review the result

- [Compare the five measured rewrites](results.md) and [interpret size measures](ontology.md#source-size-and-ai-usage).
- [Understand what tests can miss](testability.md) and [what the checks leave open](support.md#what-is-not-checked).
- [Try one change with a reviewer](adoption.md), [choose push checks](adoption.md#what-to-run-before-a-push) or [approve write-offs](approvals.md).

## Verify and maintain Lesscode

- [Release evidence](../.kiro/specs/unified-language-support/verification/release/README.md) and [research log](research/README.md)
- [Native core](../native/README.md) and [language support design](../.kiro/specs/unified-language-support/design.md)
- [Testing](testing.md), [CI](ci-validation.md) and [release signing](release-signing.md)
- [MIT license](../LICENSE), [third-party notices](../native/LICENSES.md), [citation](../CITATION.cff) and [Zenodo archive](https://doi.org/10.5281/zenodo.23958363)
