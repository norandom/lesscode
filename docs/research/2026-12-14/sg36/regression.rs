use lesscode_core::stream_monitor::{verify_stream_preservation, StreamContract, StreamEvent};

#[test]
fn candidate_only_sink_retains_its_report() {
    let [base, candidate]: [Vec<StreamEvent>; 2] = serde_json::from_str(r#"[[], [{"sink": "y", "payload": "a", "seq": 1}]]"#).unwrap();
    let contract = StreamContract {
        monitored_sinks: vec!["x".into(), "y".into(), "z".into()],
        commutative_sinks: ["z".into()].into_iter().collect(),
    };
    let actual = verify_stream_preservation(&base, &candidate, &contract);
    let expected: serde_json::Value = serde_json::from_str(r#"[{"sink": "y", "kind": "ContentMismatch", "witness": "Output on sink 'y' did not match original output", "expected": "", "actual": "a"}]"#).unwrap();
    assert_eq!(serde_json::to_value(actual).unwrap(), expected);
}
