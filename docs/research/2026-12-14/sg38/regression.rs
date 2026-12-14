
#[test]
fn an_unrecognized_stop_is_checked_and_retries_the_unchanged_request() {
    let run = run(
        vec![Ok(reply("violet", Stop::Other("filter".into()), 31)), complete("blue")],
        1,
    );
    assert_eq!(run.checked, ["violet", "blue"]);
    assert_eq!(run.sent.len(), 2);
    assert_eq!(json(&run.sent[1]), json(&run.sent[0]));
    let Outcome::Accepted { attempts, .. } = run.outcome else {
        panic!("retry did not accept the second reply");
    };
    assert_eq!(passed(&attempts), [false, true]);
}
