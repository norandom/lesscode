
#[test]
fn one_completed_trial_can_decide_but_zero_trials_cannot() {
    let accepted = verdict(&counts(1, 0, 0, 1), false);
    assert_eq!(accepted, Verdict::GoodEnoughWithRepair);
    assert_eq!(accepted.exit(), 0);
    assert_eq!(verdict(&counts(1, 0, 0, 1), true), Verdict::GoodEnoughSoFar);
    assert_eq!(
        verdict(&counts(1, 0, 0, 0), false),
        Verdict::NotGoodEnoughAsIs
    );
    for quick in [false, true] {
        assert!(matches!(
            verdict(&counts(0, 0, 0, 0), quick),
            Verdict::NoVerdict { .. }
        ));
    }
}
