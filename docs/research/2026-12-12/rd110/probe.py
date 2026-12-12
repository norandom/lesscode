"""RD1 research only. Run against the two pinned clean trees mounted in /lab."""
import hashlib
import json
from pathlib import Path
import subprocess

core = "/lab/lesscode-core-x86_64-unknown-linux-gnu/lesscode-core"


def probe(repo, module, name, omit=None):
    root = Path("/lab", repo)
    files = sorted(str(p.relative_to(root)) for folder in ("src", "tests")
                   for p in (root / folder).rglob("*.py") if not p.is_symlink())
    assert len(files) <= 100
    if omit:
        files.remove(omit)
    args = [core, "deconvolute", "measure-scope", "--lang", "python", "--root", root]
    for path in files:
        args.extend(["--file", path])
    raw = subprocess.check_output(args, timeout=60)
    data = json.loads(raw)
    assert data["receipt"] == "scope-calls-v2" and sorted(data["files"]) == files
    seed = [f"src/{repo}/{module}.py", name]
    edges = [edge for edge in data["edges"] if seed in (edge[:2], edge[2:])]
    selected = sorted({f for edge in edges for f in edge[::2]} | {seed[0]})
    mentions = {f: [i for i, line in enumerate((root / f).read_text().splitlines(), 1)
                    if name in line] for f in files}
    return dict(repo=repo, omitted=omit, seed=seed, pack=data["pack_sha256"],
                receipt_sha256=hashlib.sha256(raw).hexdigest(),
                fields=sorted(data), total=data["total"], source=len(files) -
                sum(f.startswith("tests/") for f in files), files=len(files),
                selected=selected, edges=edges,
                mentions={f: lines for f, lines in mentions.items() if lines})


cases = [probe("click", "utils", "format_filename"),
         probe("itsdangerous", "encoding", "base64_decode"),
         probe("itsdangerous", "encoding", "base64_decode", "src/itsdangerous/signer.py")]
print(json.dumps(cases, indent=2))
