"""Combine the frozen SG23 grouping trace with the qualified SG25 line-set bit."""
import ast
import shutil
import subprocess
from pathlib import Path

from observe import instrument

tree = ast.parse(Path("sg23_trace.py").read_text())
trace, = [ast.literal_eval(node.value) for node in tree.body if isinstance(node, ast.Assign)
          and any(isinstance(t, ast.Name) and t.id == "trace" for t in node.targets)]
original = Path("original.rs").read_text()
site = "    for sink in all_sinks {"
for name, source in [("clean-trace", original), ("line-trace", instrument(original))]:
    assert source.count(site) == 1
    Path("src/stream_monitor.rs").write_text(source.replace(site, trace + site))
    subprocess.run(["cargo", "build", "--locked"], check=True)
    shutil.copy("target/debug/lesscode-core", name)
