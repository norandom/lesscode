from pathlib import Path
src = Path("src/stream_monitor.rs")
text = src.read_text()
start = text.index("    let mut base_by_sink:")
end = text.index("    check_stream_ordering",start)
replacement = '''    let mut text_by_sink: BTreeMap<&str, (String, String)> = BTreeMap::new();
    for event in baseline {
        text_by_sink.entry(&event.sink).or_default().0.push_str(&event.payload);
    }
    for event in candidate {
        text_by_sink.entry(&event.sink).or_default().1.push_str(&event.payload);
    }
    for (sink, (base_text, cand_text)) in text_by_sink {
        check_sink_content(
            sink,
            &base_text,
            &cand_text,
            contract.commutative_sinks.contains(sink),
            &mut divergences,
        );
    }

'''
src.write_text(text[:start] + replacement + text[end:])
