"""Exploratory syntax evidence for RD2. No specimen imports."""
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess

LAB = Path("/lab")
CORE = LAB / "lesscode-core-x86_64-unknown-linux-gnu/lesscode-core"


def check(files, expected):
    if files.keys() != expected.keys():
        raise ValueError("file set differs")
    for path, data in files.items():
        blob = f"blob {len(data)}\0".encode() + data
        if hashlib.sha1(blob).hexdigest() != expected[path]:
            raise ValueError(f"stale {path}")


def bindings(tree, module, package):
    names = {}
    for node in tree.body:
        if isinstance(node, ast.ImportFrom):
            relative = "." * node.level + (node.module or "")
            base = importlib.util.resolve_name(relative, package)
            for alias in node.names:
                names[alias.asname or alias.name] = (base + "." + alias.name, node.lineno)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                first = alias.name.split(".")[0]
                names[alias.asname or first] = (alias.name if alias.asname else first, node.lineno)
        elif isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            names[node.name] = (module + "." + node.name, node.lineno)
    return names


def probe(repo, source, name):
    root = LAB / repo
    manifest = (LAB / (repo + ".tree")).read_bytes()
    expected = {}
    for line in manifest.decode().splitlines():
        info, path = line.split("\t")
        mode, kind, oid = info.split()
        assert mode == "100644" and kind == "blob"
        expected[path] = oid
    files = {str(p.relative_to(root)): p.read_bytes() for folder in ("src", "tests")
             for p in (root / folder).rglob("*.py") if not p.is_symlink()}
    assert len(files) <= 100
    check(files, expected)
    controls = []
    if repo == "itsdangerous":
        missing = files.copy()
        del missing["src/itsdangerous/signer.py"]
        for changed in (missing, {**files, source: files[source] + b"\n"}):
            try:
                check(changed, expected)
            except ValueError as exc:
                controls.append(str(exc))
            else:
                raise AssertionError("inventory mismatch accepted")
    args = [CORE, "deconvolute", "measure-scope", "--lang", "python", "--root", root]
    for path in sorted(files):
        args.extend(["--file", path])
    raw = subprocess.check_output(args, timeout=60)
    data = json.loads(raw)
    assert sorted(data["files"]) == sorted(files)
    edges = [e for e in data["edges"] if [source, name] in (e[:2], e[2:])]
    target = source[4:-3].replace("/", ".") + "." + name
    calls, exports, outgoing, unresolved, fields = [], [], [], [], []
    selected = {source}
    for path, content in sorted(files.items()):
        tree = ast.parse(content, path)
        module = path.removeprefix("src/")[:-3].replace("/", ".")
        package = module.rpartition(".")[0]
        names = bindings(tree, module, package)
        if path.endswith("/__init__.py") and names.get(name, (None,))[0] == target:
            exports.append([path, names[name][1]])
            selected.add(path)
        parents = {child: node for node in ast.walk(tree) for child in ast.iter_child_nodes(node)}
        for call in ast.walk(tree):
            if not isinstance(call, ast.Call):
                continue
            owner = call
            chain = []
            while owner in parents:
                owner = parents[owner]
                if isinstance(owner, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    chain.append(owner)
            if not chain:
                continue
            label = ".".join(n.name for n in reversed(chain))
            spelling = ast.unparse(call.func)
            head, dot, rest = spelling.partition(".")
            binding, line = names.get(head, (head, None))
            candidate = binding + dot + rest
            if path == source and label == name:
                outgoing.append([call.lineno, candidate])
            if spelling.split(".")[-1] != name and candidate != target:
                continue
            site = [path, label, chain[0].lineno, call.lineno]
            if candidate != target:
                unresolved.append(site + [candidate])
                continue
            calls.append(site + [line])
            selected.add(path)
            assignment = parents[call]
            if len(chain) < 2 or not isinstance(assignment, (ast.Assign, ast.AnnAssign)):
                continue
            targets = assignment.targets if isinstance(assignment, ast.Assign) else [assignment.target]
            for field in targets:
                if not isinstance(field, ast.Attribute):
                    continue
                for method in chain[1].body:
                    if isinstance(method, ast.FunctionDef):
                        for read in ast.walk(method):
                            if (isinstance(read, ast.Attribute) and isinstance(read.ctx, ast.Load)
                                    and ast.unparse(read) == ast.unparse(field)):
                                fields.append(site + [ast.unparse(field), method.name, read.lineno])
    return dict(seed=target, inventory_sha256=hashlib.sha256(manifest).hexdigest(),
                files=len(files), tests=sum(p.startswith("tests/") for p in files),
                controls=controls, receipt_sha256=hashlib.sha256(raw).hexdigest(),
                pack=data["pack_sha256"], native=edges, selected=sorted(selected),
                callers=sorted(calls), exports=exports, outgoing=sorted(outgoing),
                possible_reads=fields, other_spellings=sorted(unresolved))


print(json.dumps([probe("click", "src/click/utils.py", "format_filename"),
                  probe("itsdangerous", "src/itsdangerous/encoding.py", "base64_decode"),
                  probe("werkzeug", "src/werkzeug/sansio/utils.py", "get_host")], indent=2))
