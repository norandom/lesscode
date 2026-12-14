"""Research record and committed guard for C with an initially absent ledger."""
from datetime import datetime, timezone
import json
import stat
import subprocess as sp
from bind import (Refused, check_inputs, current, encode, git, ledger, manifest,
                  pins, require, required, sha, spec)

artifacts = required | {"baseline.jsonl", "tools.sha256"}
outputs = artifacts | {"verdict.json", "manifest.json"}


def selected():
    require(current.is_file(), "no selection")
    state = json.loads(current.read_bytes())
    require("manifest" in state and "verdict" in state, "incomplete check")
    require(all(state.get(k) == v for k, v in pins.items()), "selection inputs")
    return state


def verify(state, bundle):
    require(set(bundle) == outputs, "inventory")
    raw = bundle["verdict.json"]
    require(sha(raw) == state["verdict"], "verdict")
    verdict = json.loads(raw)
    identity = dict(pins, attempt=state["attempt"])
    binding = dict(identity, manifest=state["manifest"])
    require(verdict["binding"] == binding, "verdict binding")
    data = bundle["manifest.json"]
    require(sha(data) == state["manifest"], "manifest")
    files = {k: bundle[k] for k in artifacts}
    require(data == manifest(identity, files), "artifact bytes")
    return verdict


def entry(verdict, raw, date):
    row = {k: verdict[k] for k in ("step", "base", "revision", "result", "hashes", "size")}
    fields = ("file", "function", "before", "after")
    functions = [{k: f[k] for k in fields} for f in verdict["functions"]]
    return encode(dict(row, functions=functions, date=date, previous="", verdict_sha256=sha(raw)))


def regular(path):
    require(stat.S_ISREG(path.lstat().st_mode) and not path.stat().st_mode & 0o111,
            "output mode")
    return path.read_bytes()


def validate_line(line, verdict, raw):
    try:
        date = json.loads(line)["date"]
        datetime.strptime(date, "%Y-%m-%d")
    except (ValueError, KeyError, TypeError) as error:
        raise Refused("ledger format") from error
    require(line == entry(verdict, raw, date), "ledger content")


def record(repo):
    state = selected()
    check_inputs(repo, "HEAD")
    folder = repo / spec
    bundle = {p.name: regular(p) for p in folder.iterdir() if p.name != "step.json"}
    verdict = verify(state, bundle)
    raw = bundle["verdict.json"]
    path = repo / ledger
    if path.exists():
        validate_line(regular(path), verdict, raw)
        return "unchanged"
    line = entry(verdict, raw, datetime.now(timezone.utc).date().isoformat())
    path.parent.mkdir(exist_ok=True, parents=True)
    check_inputs(repo, "HEAD")
    require(selected() == state, "superseded")
    # C has no ledger. Exclusive creation compares its absent predecessor.
    with path.open("xb") as stream:
        stream.write(line)
    return "appended"


def tree(repo, rev):
    items = sp.check_output(["git", "ls-tree", "-rz", rev], cwd=repo).split(b"\0")
    result = {}
    for item in items[:-1]:
        info, path = item.decode().split("\t", 1)
        result[path] = info.split()
    return result


def guard(repo, rev):
    state = selected()
    commit = git(repo, "rev-parse", rev)
    require(git(repo, "show", "-s", "--format=%P", commit) == pins["revision"], "parent")
    check_inputs(repo, commit + "^")
    before = tree(repo, pins["revision"])
    after = tree(repo, commit)
    added = {spec + k for k in outputs} | {ledger}
    require(set(after) - set(before) == added, "committed outputs")
    require(all(after.get(k) == v for k, v in before.items()), "changed input")

    def read(path):
        mode, kind, oid = after[path]
        require((mode, kind) == ("100644", "blob"), "committed mode")
        return sp.check_output(["git", "cat-file", "blob", oid], cwd=repo)

    bundle = {k: read(spec + k) for k in outputs}
    verdict = verify(state, bundle)
    validate_line(read(ledger), verdict, bundle["verdict.json"])
    return "accepted"
