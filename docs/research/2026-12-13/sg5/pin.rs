
#[test]
fn sg5_two_trials_stop_after_the_first_endpoint_failure() {
    // Word 32. The second trial would reject both replies if started.
    let mut replies = VecDeque::from([refused(), reply("bad"), reply("bad")]);
    let counts = measure(
        &mut |_| replies.pop_front().unwrap(),
        &two_tasks(),
        &mut |_, text| repair::Verdict {
            passed: text == "good",
            reasons: vec!["wrong".into()],
        },
        2,
        1,
    );
    assert_eq!(replies.len(), 2, "the second trial must remain unstarted");
    assert_eq!((counts.not_run, counts.calls), (2, 0));
}
