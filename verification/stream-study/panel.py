"""Fresh fault panel. Each substitution is confined to the frozen research copy."""
EDITS = {
    "terminal_separator": [
        ("base_text.lines().collect()", "base_text.split('\\n').collect()"),
        ("cand_text.lines().collect()", "cand_text.split('\\n').collect()"),
    ],
    "sorted_witness": [
        ('format!("Commutative sink \'{sink}\' content mismatch"),\n                expected: base_text.to_string(),',
         'format!("Commutative sink \'{sink}\' content mismatch"),\n                expected: base_lines.join("\\n"),'),
    ],
    "suffix_as_prefix": [
        ("if base_text.starts_with(cand_text) {",
         "if base_text.starts_with(cand_text) || base_text.ends_with(cand_text) {"),
    ],
    "empty_order_events": [
        (".filter(|e| !contract.commutative_sinks.contains(&e.sink))",
         ".filter(|e| !e.payload.is_empty() && !contract.commutative_sinks.contains(&e.sink))"),
    ],
}
