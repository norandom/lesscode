//! Requirement 8.6 beside 11.2 (task 9.1): the core builds the call fact of a
//! receipt from what `lesscode-model call` reported, through its launcher. A
//! reply that carries the name the endpoint reported gives the same fact as
//! one without it, so new receipts keep their form and earlier ones verify as
//! before. The launcher starts the binary of this crate against a stub.

mod binary;
mod stub_endpoint;

use binary::EndpointFile;
use lesscode_core::jsonval::to_serde;
use lesscode_core::seam::{VARIABLE, call_through_seam};
use serde_json::Value;
use stub_endpoint::{chat_reply_named, ok, start};

/// The call fact the core writes for one call through the endpoint file.
fn fact(file: &EndpointFile) -> Value {
    let reply = call_through_seam(
        Some(file.0.as_path()),
        "Answer briefly.",
        "Say ok.",
        100,
        None,
        None,
    )
    .unwrap_or_else(|failure| panic!("{}", failure.reason));
    assert_eq!(reply.text, "ok");
    to_serde(&reply.meta)
}

#[test]
fn a_reported_name_leaves_the_call_fact_of_a_receipt_as_it_was() {
    // SAFETY: this test binary holds this one test and nextest runs it in a
    // process of its own, so no other thread reads the environment meanwhile.
    unsafe {
        std::env::set_var(VARIABLE, env!("CARGO_BIN_EXE_lesscode-model"));
        for set_for_a_run in [
            "LESSCODE_MODEL_ENV",
            "LESSCODE_MODEL_NAME",
            "LESSCODE_MODEL_REASONING_EFFORT",
        ] {
            std::env::remove_var(set_for_a_run);
        }
    }

    let stub = start(vec![
        ok(chat_reply_named("ok", "stop", Some("stub-model-2026-12"))),
        ok(chat_reply_named("ok", "stop", None)),
    ]);
    let file = EndpointFile::new("receipt-fact", &stub.address);
    let named = fact(&file);
    let unnamed = fact(&file);
    assert_eq!(stub.seen().len(), 2);

    let keys = |fact: &Value| {
        let mut keys: Vec<String> = fact.as_object().unwrap().keys().cloned().collect();
        keys.sort();
        keys
    };
    assert_eq!(
        keys(&named),
        [
            "mode",
            "request_sha256",
            "response_sha256",
            "seconds",
            "sent",
            "stop_reason",
            "system_sha256",
            "usage",
            "user_sha256",
            "waits"
        ]
    );
    assert_eq!(keys(&named), keys(&unnamed));
    assert_eq!(named["mode"], "seam-1");
    assert_eq!(
        named["sent"]["model"], "stub-model",
        "the name that was sent"
    );
    for same in [
        "sent",
        "stop_reason",
        "usage",
        "waits",
        "system_sha256",
        "user_sha256",
        "request_sha256",
        "response_sha256",
    ] {
        assert_eq!(named[same], unnamed[same], "{same}");
    }
    let text = named.to_string();
    assert!(!text.contains("reported_model"), "{text}");
    assert!(!text.contains("stub-model-2026-12"), "{text}");
}
