"""Rebase SG38 case deltas onto the two fresh bundles. Keep verdicts independent."""
import json
import shutil
import subprocess as sp
import sys
from bind import (Refused, current, encode, git, ledger, old, out, pins, require,
                  root, sha, spec, verify_outputs)
from lifecycle import guard, record

history = root / "history"
cases = json.loads((old / "challenges.json").read_bytes())
clean = out / "selected/bundle"
expected = out / "control.ledger"


def trial_copy(name, row):
    repo = root / ("case-" + name)
    git(root, "clone", "-q", "-b", "main", history, repo)
    git(repo, "config", "user.name", "Research")
    git(repo, "config", "user.email", "study@localhost")
    parent = git(history, "rev-parse", row["commit"] + "^")
    git(repo, "switch", "-qc", "step/replies", parent)
    git(repo, "branch", "-f", "main", row["base"])
    source = out / "first/bundle" if name == "previous" else clean
    shutil.copytree(source, repo / spec, dirs_exist_ok=True)
    return repo


def transfer(repo, row):
    ref = row["commit"]
    changes = git(history, "diff", "--name-status", cases["control"]["commit"], ref, "--", spec)
    for line in changes.splitlines():
        status, path = line.split("\t")
        dest = repo / path
        if status == "D":
            dest.unlink()
        elif dest.name != "manifest.json":  # previous uses its entire first bundle
            data = sp.check_output(["git", "show", ref + ":" + path], cwd=history)
            if dest.name == "evidence.json":
                attempt = json.loads(dest.read_bytes())["attempt"]
                data = encode(dict(json.loads(data), attempt=attempt))
            dest.write_bytes(data)


def extra(repo, name):
    folder = repo / spec
    if name == "mode":
        (folder / "solver.out").chmod(0o755)
    if name == "manifest":
        (folder / "manifest.json").write_bytes((out / "first/bundle/manifest.json").read_bytes())
    if name == "receipt":
        shutil.copy(out / "first/bundle/receipt.json", folder)
    if name == "verdict":
        (folder / "verdict.json").write_bytes((clean / "verdict.json").read_bytes() + b" ")
    if name == "conflict":
        path = repo / ledger
        path.parent.mkdir(parents=True)
        path.write_bytes(expected.read_bytes() * 2)


def judge(action, *args):
    try:
        return action(*args)
    except Refused as reason:
        return "refused " + str(reason)


def snapshot(path):
    return sha(path.read_bytes()) if path.exists() else None


def commit(repo, name):
    git(repo, "add", ".")
    git(repo, "commit", "-qm", name)
    revision = git(repo, "rev-parse", "HEAD")
    git(history, "fetch", "-q", repo, "HEAD:refs/heads/trials/" + name)
    return revision


def compare_native(repo):
    other = trial_copy("native", cases["control"])
    args = ["core", "step", "record", "--repo", other, "--declaration", spec + "step.json"]
    sp.run(args, cwd=other, check=True)
    require((other / ledger).read_bytes() == (repo / ledger).read_bytes(), "native ledger")


def trial(name):
    row = cases.get(name, cases["control"])
    repo = trial_copy(name, row)
    transfer(repo, row)
    extra(repo, name)
    path = repo / ledger
    before = snapshot(path)
    result = judge(record, repo)
    after = snapshot(path)
    if name == "control":
        require(result == "appended" and record(repo) == "unchanged", "repeat")
        require(snapshot(path) == after, "duplicate append")
        shutil.copy(path, expected)
        compare_native(repo)
    if not path.exists():
        path.parent.mkdir(exist_ok=True, parents=True)
        shutil.copy(expected, path)
    revision = commit(repo, name)
    # Opposite working bytes expose any fallback from the committed snapshot.
    (repo / spec / "solver.out").write_bytes(b"sat\n" if name == "control" else b"unsat\n")
    verdict = judge(guard, repo, revision)
    return dict(record=result, before=before, after=after, guard=verdict,
                commit=revision, base=row["base"], source=row["commit"])


def extra_guards():
    repo = root / "case-control"
    git(repo, "restore", ".")
    result = {}
    for name in ("extra-file", "no-ledger", "input-change"):
        git(repo, "switch", "-q", "--detach", pins["revision"])
        git(repo, "restore", "--source=step/replies", ".")
        if name == "extra-file":
            (repo / "extra").write_text("unregistered")
        if name == "no-ledger":
            (repo / ledger).unlink()
        if name == "input-change":
            (repo / "src/repair.rs").write_text("// changed")
        rev = commit(repo, name)
        result[name] = dict(commit=rev, guard=judge(guard, repo, rev))
    for name, parents in (("empty", [pins["revision"]]),
                          ("merge", [pins["revision"], pins["base"]])):
        tree = git(repo, "rev-parse", parents[0] + "^{tree}")
        if name == "merge":
            tree = git(repo, "rev-parse", "step/replies^{tree}")
        flags = [x for parent in parents for x in ("-p", parent)]
        rev = git(repo, "commit-tree", tree, *flags, "-m", name)
        git(history, "fetch", "-q", repo, rev + ":refs/heads/trials/" + name)
        result[name] = dict(commit=rev, guard=judge(guard, repo, rev))
    return result


def check_controls():
    proof = next((root / "proofs").iterdir())
    raw = {p.name: p.read_bytes() for p in (old / "repeat").iterdir() if p.name != "manifest.json"}
    native = (out / "selected/verdict.json").read_bytes()
    receipt = json.loads((clean / "receipt.json").read_bytes())
    del receipt["attempt"]
    raw["receipt.json"] = encode(receipt)
    verify_outputs(raw, native, proof)
    probes = {"missing": ("query.smt2", None), "sat": ("solver.out", b"sat\n"),
              "prediction": ("predicted.json", b"{}"), "extra": ("other.json", b"{}"),
              "failed": ("evidence.json", (old / "cli-guard.evidence.json").read_bytes()),
              "receipt": ("receipt.json", encode(dict(receipt, passed=False)))}
    result = {}
    for name, (key, value) in probes.items():
        bad = dict(raw)
        if value is None:
            del bad[key]
        else:
            bad[key] = value
        result[name] = judge(verify_outputs, bad, native, proof)
    return result


def run():
    retry = sys.argv[1] == "retry"
    names = ["failed-retry"] if retry else [*cases, "mode", "manifest", "receipt",
                                            "verdict", "conflict", "no-selection"]
    if not retry:
        probes = check_controls()
        (out / "probes.json").write_bytes(encode(probes))
        require(all(v and v.startswith("refused") for v in probes.values()), "probe")
    for name in names:
        if name == "no-selection":
            current.rename(root / "absent.json")
        result = trial(name)
        print(name, result, flush=True)
        (out / (name + ".json")).write_bytes(encode(result))
        if name != "control":
            require(result["before"] == result["after"], "ledger changed")
            require(all(result[k].startswith("refused") for k in ("guard", "record")), name)
        else:
            require(result["guard"] == "accepted", "control")
    if not retry:
        current_state = root / "absent.json"
        current_state.rename(current)
        guards = extra_guards()
        (out / "guards.json").write_bytes(encode(guards))
        require(all(row["guard"].startswith("refused") for row in guards.values()), "tree")


if __name__ == "__main__":
    run()
