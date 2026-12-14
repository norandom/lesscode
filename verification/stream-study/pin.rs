
#[test]
fn joins_chunks_and_compares_candidate_only_sinks_in_key_order() {
    fn event(sink: &str, payload: &str) -> StreamEvent {
        StreamEvent { sink: sink.into(), payload: payload.into(), seq: 0 }
    }
    let base = [event("x", "aa"), event("x", "b")];
    let candidate = [event("z", "z"), event("x", "a"), event("x", "b")];
    let findings = verify_stream_preservation(&base, &candidate, &StreamContract::default());
    let texts: Vec<_> = findings.iter().map(|f| (f.sink.as_str(), f.expected.as_str(), f.actual.as_str())).collect();
    assert_eq!(texts, [("x", "aab", "ab"), ("z", "", "z")]);
}
