//! The process protocol of `lesscode-model call`, through the binary against
//! a local stub endpoint (task 4.1; requirement 4.4).

mod binary;
mod stub_endpoint;

use binary::{EndpointFile, KEY, run};
use serde_json::{Value, json};
use stub_endpoint::{chat_reply, chat_reply_named, ok, start};

fn request() -> String {
    json!({
        "protocol": 1,
        "purpose": "test",
        "system": "Answer briefly.",
        "user": "Say ok.",
        "max_output_tokens": 100,
    })
    .to_string()
}

#[test]
fn an_answered_call_is_one_reply_on_standard_output_and_exit_code_0() {
    let stub = start(vec![ok(chat_reply("ok", "stop"))]);
    let file = EndpointFile::new("answered", &stub.address);
    let ran = run(
        &["call", "--endpoint-env", file.0.to_str().unwrap()],
        &request(),
    );

    assert_eq!(ran.code, Some(0), "{}", ran.err);
    let answer = ran.answer();
    assert_eq!(answer["protocol"], 1);
    assert_eq!(answer["ok"], true);
    assert_eq!(answer["reply"]["text"], "ok");
    assert_eq!(answer["reply"]["stop"], "complete");
    assert_eq!(answer["reply"]["output_tokens"], 7);
    assert_eq!(answer["reply"]["sent"]["model"], "stub-model");
    assert_eq!(answer["reply"]["sent"]["max_output_tokens"], 100);
    assert_eq!(
        ran.err, "",
        "an answered call says nothing on standard error"
    );
    ran.shows_no_key();

    let seen = stub.seen();
    assert_eq!(seen.len(), 1);
    assert_eq!(seen[0].json()["messages"][1]["content"], "Say ok.");
    assert!(seen[0].json().get("temperature").is_none());
}

/// Requirement 11.2 (task 9.1): the reply of `call` carries the name the
/// endpoint answered with, and no such field when it named none.
#[test]
fn the_reply_of_call_carries_the_reported_name_when_the_endpoint_gave_one() {
    let stub = start(vec![
        ok(chat_reply_named("ok", "stop", Some("stub-model-2026-12"))),
        ok(chat_reply_named("ok", "stop", None)),
    ]);
    let file = EndpointFile::new("reported-name", &stub.address);
    let args = ["call", "--endpoint-env", file.0.to_str().unwrap()];

    let named = run(&args, &request());
    assert_eq!(named.code, Some(0), "{}", named.err);
    let reply = &named.answer()["reply"];
    assert_eq!(reply["sent"]["model"], "stub-model");
    assert_eq!(reply["reported_model"], "stub-model-2026-12");

    let unnamed = run(&args, &request());
    assert_eq!(unnamed.code, Some(0), "{}", unnamed.err);
    let answer = unnamed.answer();
    assert_eq!(answer["protocol"], 1, "an added field, the same protocol");
    assert!(answer["reply"].get("reported_model").is_none(), "{answer}");
}

#[test]
fn a_failed_call_states_its_reason_on_standard_error_and_ends_with_exit_code_3() {
    let body = format!(r#"{{"error": {{"message": "The key {KEY} may not use this model."}}}}"#);
    let stub = start(vec![(403, "", body)]);
    let file = EndpointFile::new("failed", &stub.address);
    let ran = run(
        &["call", "--endpoint-env", file.0.to_str().unwrap()],
        &request(),
    );

    assert_eq!(ran.code, Some(3), "{}", ran.err);
    let answer = ran.answer();
    assert_eq!(answer["protocol"], 1);
    assert_eq!(answer["ok"], false);
    assert_eq!(answer["error"]["kind"], "refused");
    let reason = answer["error"]["reason"].as_str().unwrap();
    assert!(reason.contains("refused the call (status 403)"), "{reason}");
    assert!(reason.contains("may not use this model"), "{reason}");
    assert!(ran.err.contains(reason), "{}", ran.err);
    assert_eq!(
        ran.err.lines().count(),
        1,
        "the reason is said once: {}",
        ran.err
    );
    ran.shows_no_key();
    assert_eq!(stub.seen().len(), 1);
}

#[test]
fn the_record_and_the_limits_named_on_the_command_line_are_used() {
    let stub = start(vec![(
        429,
        "retry-after: 5\r\n",
        r#"{"error": {"message": "slow down"}}"#.to_owned(),
    )]);
    let file = EndpointFile::new("limits", &stub.address);
    let record = std::env::temp_dir().join(format!(
        "lesscode-model-command-{}.jsonl",
        std::process::id()
    ));
    let _ = std::fs::remove_file(&record);
    let ran = run(
        &[
            "call",
            "--endpoint-env",
            file.0.to_str().unwrap(),
            "--record",
            record.to_str().unwrap(),
            "--max-wait",
            "2",
        ],
        &request(),
    );
    let lines = std::fs::read_to_string(&record).unwrap_or_default();
    let _ = std::fs::remove_file(&record);

    assert_eq!(ran.code, Some(3), "{}", ran.err);
    assert_eq!(ran.answer()["error"]["kind"], "wait_limit");
    assert!(ran.err.contains("the limit is 2 s"), "{}", ran.err);
    assert_eq!(stub.seen().len(), 1, "a wait past the limit is not made");
    assert_eq!(lines.lines().count(), 1, "{lines}");
    let line: Value = serde_json::from_str(lines.trim()).unwrap();
    assert_eq!(line["ok"], false);
    assert_eq!(line["purpose"], "test");
    assert!(!lines.contains(KEY));
}

#[test]
fn a_request_that_cannot_be_read_ends_with_exit_code_2_and_nothing_is_called() {
    let stub = start(vec![ok(chat_reply("ok", "stop"))]);
    let file = EndpointFile::new("unreadable", &stub.address);
    let args = ["call", "--endpoint-env", file.0.to_str().unwrap()];
    let other_protocol = request().replace(r#""protocol":1"#, r#""protocol":2"#);
    let no_protocol = request().replace(r#""protocol":1,"#, "");
    let no_user = json!({"protocol": 1, "purpose": "test", "system": "", "max_output_tokens": 100})
        .to_string();

    for (input, says) in [
        ("this is not a request", "not JSON"),
        (other_protocol.as_str(), "protocol 2"),
        (no_protocol.as_str(), "no protocol"),
        (no_user.as_str(), "user"),
    ] {
        let ran = run(&args, input);
        assert_eq!(ran.code, Some(2), "{input}: {}", ran.err);
        assert!(ran.err.contains(says), "{input}: {}", ran.err);
        let answer = ran.answer();
        assert_eq!(answer["ok"], false, "{input}");
        assert_eq!(answer["error"]["kind"], "request", "{input}");
        assert!(
            answer["error"]["reason"].as_str().unwrap().contains(says),
            "{input}"
        );
    }
    assert_eq!(stub.seen().len(), 0);
}

#[test]
fn an_unusable_command_line_or_endpoint_file_ends_with_exit_code_2() {
    for args in [
        &[][..],
        &["telex"][..],
        &["call", "--nonsense", "1"][..],
        &["call", "--max-wait"][..],
        &["call", "--max-wait", "soon"][..],
    ] {
        let ran = run(args, &request());
        assert_eq!(ran.code, Some(2), "{args:?}: {}", ran.err);
        assert!(
            ran.err.contains("usage: lesscode-model call"),
            "{args:?}: {}",
            ran.err
        );
        assert_eq!(ran.out, "", "{args:?}");
    }

    let missing = std::env::temp_dir().join("lesscode-model-command-no-such-file.env");
    let ran = run(
        &["call", "--endpoint-env", missing.to_str().unwrap()],
        &request(),
    );
    assert_eq!(ran.code, Some(2), "{}", ran.err);
    assert_eq!(ran.answer()["error"]["kind"], "configuration");
    assert!(
        ran.err.contains("lesscode-model-command-no-such-file.env"),
        "{}",
        ran.err
    );
}

#[test]
fn the_binary_states_its_version() {
    let ran = binary::run(&["--version"], "");
    assert_eq!(ran.code, Some(0), "{}", ran.err);
    assert_eq!(
        ran.out.trim(),
        concat!("lesscode-model ", env!("CARGO_PKG_VERSION"))
    );
}
