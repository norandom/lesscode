# Check one change with your agent

Suppose your store calculates discounts in both the cart and the payment
service. Before sharing that code, check whether both places should reject
expired coupons. Start with the [quickstart prompt](../README.md#quickstart).

Replace checkout with a behavior you know in your own project. Look for
the rule that implements it and a test that would catch a mistake.

## Trace the rule

For a fuller trace, paste this in Codex or replace the skill name with
`/lesscode-discovery` in Claude Code.

```text
$lesscode-discovery Trace how checkout applies a discount code.
Use lesscode-core to inventory the components and languages first.
Follow a real test through the callers and helpers to the total it changes.
Do the cart and payment service both check expiry? Show which cases the
test covers, where coverage is missing and which files belong together.
Flag anything you could not verify. Stop before editing.
```

Check [language support](support.md) for each component and verify any
cross-language calls separately. If a necessary part is missing, stop
and identify the missing evidence.

For example, the cart might check expiry when a shopper adds a coupon.
The payment service might honor that price even if the coupon expires
before payment. Confirm the intended rule with the maintainer before
combining the calculations. If the rules differ intentionally, keep them separate.

## Test the missing case

If both callers should reject expired coupons, ask your agent to protect
that rule first. Adapt the prompt to the case you found.

```text
Use deconvolute to measure the related sources together. Use
protect-before-reduce to add a test for an expired coupon. Show that it
passes on the original code and fails when the expiry check is removed.
If the two callers need the same rule, use refactor-in-steps to share it.
Run the project tests. Include all helpers and changed callers in the
comparison. Show the diff, missed faults, and before and after counts of
syntax tree leaves and named nodes. Stop before committing.
```

## Review the change

A [step check](steps.md) tests the declared change. The
[size verdict](results.md) measures the reduction. An accepted step can
still have a `marginal` size verdict. Review the diff and remaining gaps
with someone who knows the code. If shared state is the issue, use
[untangle-state](state-refactoring.md) to compare what each caller can change.

[How the skills work together](commands.md#how-one-skill-leads-to-the-next) · [Try the CLI](cli-examples.md)

[Lesscode documentation](README.md)
