# Lesscode 3.0 documentation

[Quickstart](../README.md#quickstart) · [Latest release](https://github.com/norandom/lesscode/releases/latest) · [3.0 release notes](releases/3.0.0.md)

## Start here

If you use a coding agent, [install the CLI and five skills](install.md)
and [trace a checkout discount](first-change.md) before changing any code.
Your agent can keep using its own model. To try Lesscode without an agent,
[compare two Rust files](cli-examples.md#1-measure-the-reduction).

| I need to | Guide |
| --- | --- |
| Install or verify a download | [Linux and macOS](install.md#linux-or-macos), [Windows](install.md#windows-powershell), [signatures](release-signing.md#verify-a-download) and [source builds](install.md#build-from-source) |
| Find or update a skill | [Supported agents](agents.md#install-globally-for-your-user), [project setup](agents.md#copy-the-skills-into-your-project), [conflicts](agents.md#back-up-and-update-the-skills) and [verification](agents.md#verify-in-a-new-session) |
| Check my codebase | [Language support](support.md), [mixed projects](agents.md#check-a-mixed-project) and [existing projects](agents.md#brownfield-onboarding) |
| Let Lesscode generate candidates | [Optional LLM setup](install.md#optional-llm-setup) and [provider settings](model-endpoint.md#guided-setup) |

## Make a change

[Skill and command index](commands.md) · [CLI examples](cli-examples.md)

| Decision | Agent skill | What to check |
| --- | --- | --- |
| Which files belong together? | [lesscode-discovery](../.agents/skills/lesscode-discovery/SKILL.md) | [Follow a test through its callers](driver.md#start-from-a-reviewed-test-call) and flag missing coverage. |
| What could I remove? | [deconvolute](../.agents/skills/deconvolute/SKILL.md) | [Measure the related files together](driver.md#reviewed-discovery), including changed callers. |
| Which mistakes would tests miss? | [protect-before-reduce](../.agents/skills/protect-before-reduce/SKILL.md) | [Run fault tests](driver.md#run-configuration) and [protect the behavior](steps.md#protect-what-you-will-change-step-protect). |
| Can two state changes conflict? | [untangle-state](../.agents/skills/untangle-state/SKILL.md) | [Trace the possible states](state-refactoring.md) and compare [worked examples](examples/README.md). |
| Did the edit pass? | [refactor-in-steps](../.agents/skills/refactor-in-steps/SKILL.md) | [Check one step](steps.md) and inspect [what the checks leave open](support.md#what-is-not-checked). |

## Review the result

- [Read the measured reductions](results.md) and [see the underlying trials](evidence/README.md). A smaller rewrite can still fail a behavior check.
- [Interpret size measures](ontology.md#source-size-and-ai-usage), [understand test limits](testability.md) and [compare reports](examples/report-set/README.md).
- [Try one change with a reviewer](adoption.md), [choose push checks](adoption.md#what-to-run-before-a-push) or [approve write-offs](approvals.md).

## Verify and maintain Lesscode

- [Release evidence](../.kiro/specs/unified-language-support/verification/release/README.md), [research log](research/README.md) and [trial records by topic](evidence/README.md#inspect-the-underlying-work)
- [Native core](../native/README.md), [language architecture and extension](support.md#how-language-support-works), [step design](../.kiro/specs/gradual-refactoring-steps/design.md) and [driver design](../.kiro/specs/agnostic-annotation-driver/design.md)
- [Testing](testing.md), [CI platforms](ci-validation.md#multi-platform-and-multi-architecture-ci-matrix), [Dagger](ci-validation.md#rust-core-dagger-and-actions) and [release signing](release-signing.md)
- [Documentation design](maintainers/documentation-design.md), [MIT license](../LICENSE), [third-party notices](../native/LICENSES.md), [citation](../CITATION.cff) and [Zenodo archive](https://doi.org/10.5281/zenodo.23958363)
