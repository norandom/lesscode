"""Instrument the original module only, observing its actual concatenated texts."""
def instrument(source):
    sites = [
        ("    for sink in all_sinks {", "    let mut same_lines = true;\n    for sink in all_sinks {"),
        ("        check_sink_content(sink,", '''        if sink == "z" {
            let baseline: BTreeSet<_> = base_text.lines().collect();
            let candidate: BTreeSet<_> = cand_text.lines().collect();
            same_lines = baseline == candidate;
        }
        check_sink_content(sink,'''),
        ("    divergences\n}", '    print!("{}\\t", u8::from(same_lines));\n    divergences\n}'),
    ]
    for old, new in sites:
        assert source.count(old) == 1
        source = source.replace(old, new)
    return source
