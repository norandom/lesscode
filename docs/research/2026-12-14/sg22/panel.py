"""Frozen substitutions in the Rust monitor. Each original occurs once."""
EDITS = {
    "clean": [],
    "equivalent": [("cand_lines.sort_unstable();", "cand_lines.sort();")],
    "training": [("all_sinks.extend(cand_by_sink.keys().copied());", "")],
    "byte_count": [("base_text.len() - cand_text.len()",
                    "base_text.chars().count() - cand_text.chars().count()")],
    "line_multiplicity": [("if base_lines != cand_lines {",
                           "base_lines.dedup(); cand_lines.dedup(); if base_lines != cand_lines {")],
    "sink_multiplicity": [("if sorted_base == sorted_cand {",
                           "sorted_base.dedup(); sorted_cand.dedup(); if sorted_base == sorted_cand {")],
    "finding_order": [("    divergences\n}", "    divergences.reverse();\n    divergences\n}")],
}
