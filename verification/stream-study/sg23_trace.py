"""Observe the actual grouped payload vectors immediately before comparison."""
from pathlib import Path
import subprocess

source = Path("src/stream_monitor.rs")
original = Path("original.rs").read_text()
site = "    for sink in all_sinks {"
trace = '''
    let counts = ["x", "y", "z"].map(|sink| {
        let base = base_by_sink.get(sink);
        let cand = cand_by_sink.get(sink);
        (base.map_or(0, |v| v.len()), cand.map_or(0, |v| v.len()),
         cand.and_then(|v| v.last()).copied())
    });
    print!("{}\\t", serde_json::to_string(&counts).unwrap());
'''
assert original.count(site) == 1
for name in ("clean", "training"):
    variant = original
    if name == "training":
        variant = variant.replace("all_sinks.extend(cand_by_sink.keys().copied());", "")
    source.write_text(variant.replace(site, trace + site))
    subprocess.run(["cargo", "build", "--locked"], check=True)
    subprocess.run(["cp", "target/debug/lesscode-core", name + "-trace"], check=True)
