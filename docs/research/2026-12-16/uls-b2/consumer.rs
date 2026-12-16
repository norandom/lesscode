// Disposable example linked against the unmodified public library.
use lesscode_core::{
    adapter_traits::CoverageGap,
    adapters::rust::threshold::effects::Record,
    jsonval::from_serde,
    recording::first_diff,
    step::declaration::Declaration,
    stream_monitor::{verify_stream_preservation, StreamContract, StreamEvent},
};
use serde_json::{json, Value};
use std::io::{self, BufRead};

fn stream(events: &Value) -> Vec<StreamEvent> {
    events.as_array().unwrap().iter().enumerate().map(|(seq, line)| StreamEvent {
        sink: "stdout".into(),
        payload: line.as_str().unwrap().to_string(),
        seq,
    }).collect()
}

fn diff(a: &Value, b: &Value) -> Option<String> {
    first_diff(&from_serde(a), &from_serde(b), "")
}

fn parse(step: &Value) -> Option<String> {
    Declaration::parse(&serde_json::to_vec(step).unwrap()).err()
}

fn main() {
    let contract = StreamContract {
        monitored_sinks: vec!["stdout".into()],
        ..Default::default()
    };
    for line in io::stdin().lock().lines() {
        let q: Value = serde_json::from_str(&line.unwrap()).unwrap();
        let base = &q["reference"];
        let observed = &q["observed"];
        let a = &base["events"];
        let b = &observed["events"];
        let streams = verify_stream_preservation(&stream(a), &stream(b), &contract);
        let mut step = q["step"].clone();
        let plain = parse(&step);
        step["bindings"] = observed["binding"].clone();
        let extended = parse(&step);
        let bytes = serde_json::to_vec(observed).unwrap();
        let decoder = Record::decode(&bytes, &[]).err();
        let gap: CoverageGap = serde_json::from_value(observed["gap"].clone()).unwrap();
        let roundtrip = serde_json::to_value(gap).unwrap();
        println!("{}", json!({
            "case": q["case"], "stream": streams, "event_diff": diff(a, b),
            "binding_diff": diff(&base["binding"], &observed["binding"]),
            "gap_diff": diff(&base["gap"], &observed["gap"]),
            "identity_diff": diff(&q["expected_identity"], &observed["identity"]),
            "step_error": plain, "extension_error": extended,
            "decoder_error": decoder, "retained_gap": roundtrip
        }));
    }
}
