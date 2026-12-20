# Try Lesscode with one change and one reviewer

Use the first trial to test whether the receipts help a review you already do.
Pick one module with checks you understand and a proposed simplification small
enough to review by hand. You do not need to make a team-wide commitment.

## Agree on what the result will mean

Use measurements to review the change. A `marginal` verdict means the
rewrite fell short of the [size thresholds](results.md). It can still
simplify a rule. Inspect any reported write sites or gaps before deciding.

Before running, the module owner and a regular reviewer should agree on the
source scope, the tests that count as behavioral evidence, and any size
ceiling. Record what remains unchecked. The person proposing the change should
not relax those rules after seeing the outcome.

If your team cannot discuss a failed trial without blaming its author, agree
on that review practice before adding a gate. This guide assumes a voluntary
trial.

## Run a trial you can inspect

1. [Install Lesscode](../README.md#install) and run `lesscode-core --version`.
2. Check [language support and limits](support.md). Agree on the behavior
   and the test that should exercise it.
3. [Trace the callers and helpers](driver.md#reviewed-discovery). Use
   `deconvolute measure-scope` on related files together for each language.
   Check language boundaries separately. If a necessary part is missing,
   resolve the gap before judging the change.
4. [Measure the reduction](cli-examples.md#1-measure-the-reduction) and
   inspect writes with `deconvolute analyze`. Include moved code, new
   helpers and changed callers. Keep receipts outside the source tree.
5. Run the project tests on both versions. Use
   [fault tests](cli-examples.md#3-see-which-faults-your-tests-catch) to
   see which mistakes the suite misses. A fault that cannot compile tells
   you nothing about the tests. Even catching every fault cannot establish
   that the two versions behave identically.
6. Let the reviewer read the receipts next to the diff. Record whether they
   affected the review, what setup they cost, and which important behavior
   nothing checked.

Do not rely on a result as a blocking gate if identical inputs produce
different receipts, if a receipt reports `"passed": true` for something the
command did not examine, or if a command changes your sources. Reproduce and
report those cases. A shorter candidate that fails your tests must be rejected
whatever the density receipt says.

## From a receipt to a checked step

For a verdict, put the proposed change on a branch, declare it as a step,
and run `step check` ([refactoring in checked steps](steps.md)). Exit code 0
says the change stayed in its declared files and size, your tests pass before
and after, and no function lost fault sensitivity. Agree on two things before
you use it with others.

- Who may record an override, and that its reason is read by someone.
- That an accepted step is still reviewed. The check does not show the change
  behaves the same, and it does not judge whether a new test asserts the right
  behaviour ([what no command checks](steps.md#what-no-command-checks)).

Use `step plan` to find a function your tests already cover well.

## What to run before a push

| When | What to do |
| --- | --- |
| Before a refactor | Trace one behavior with `lesscode-discovery`. Measure its files together and include them in `step plan` to see which planted faults the tests miss. |
| Before editing risky code | Add tests for missed behavior. Use `step pin` to show each test passes on the original code and fails on the fault. |
| After a declared step | Run `step check`, review the verdict and commit it. Recheck if the covered code, tests or declaration change. |
| Before every push | Run your usual fast tests. For declared steps, use `step guard` to verify the committed verdict still matches. It reuses the result without rerunning fault tests. |
| In CI | Run the project suite. If the team requires checked steps, enforce the guard on the pushed revision so a skipped local hook cannot bypass it. |

Choose [the step hook](steps.md#6-the-boundary-step-guard-and-the-hook)
for the guard and configured budgets or [the budget hook](cli-examples.md#5-stop-a-push-that-breaks-the-ceilings)
for Rust budgets alone. Both write the same Git hook. Neither runs your
regular tests. The guard passes branches with no declared step.

## Before you install the pre-push hook

The hook is the one part that can stop other people's work. Check these conditions first.

- Everyone who pushes has `lesscode-core` on `PATH`. Without it every push
  fails, and `LESSCODE_SKIP_HOOK=1` does not help because the binary never
  starts. The fix is to correct `PATH` or delete `.git/hooks/pre-push`.
- For budget checks, the budgets file lists every Rust file under the
  governed root, with ceilings the owners accept. A new file fails the check
  until someone lists it.
- The team agrees who may raise a ceiling and how that is recorded.
- The hook is local to each clone. It is not installed by cloning, and it is
  not a substitute for running the same check in CI.
- `deconvolute install-hook` checks the budgets only. `step install-hook`
  also runs the step guard for every pushed branch.

## Expand only after the first review is useful

Have the module owner and reviewer show the actual receipts to a nearby team
working on similar code. Involve a CI maintainer when moving from an advisory
review to enforcement. Those roles are suggested starting points, not a claim
that we know your team's trust network.

Keep a way to report false alarms, unsuitable thresholds and missing language
support. Agree on exceptions before enforcement and keep the original
receipts. Reconsider adoption if setup and review cost outweigh the decisions
the receipts improve.
