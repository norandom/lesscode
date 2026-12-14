"""Re-run the decisions from retained commits in a fresh SG20 directory."""
import json
from bind import current, out, root, ledger, git, Refused, spec
from lifecycle import guard, record

assert __debug__, "run without -O"


def replay(action, *args):
    try:
        return action(*args)
    except Refused as reason:
        return "refused " + str(reason)


def read(name):
    return json.loads((out / (name + ".json")).read_bytes())


def check_record(repo, row):
    git(repo, "switch", "-q", "--detach", "HEAD^")
    source = "--source=" + row["commit"]
    git(repo, "restore", source, "--", spec)
    if row["before"] is not None:
        git(repo, "restore", source, "--", ledger)
    path = repo / ledger
    before = path.read_bytes() if path.exists() else None
    assert replay(record, repo) == row["record"]
    after = path.read_bytes() if path.exists() else None
    if row["record"] == "appended":
        assert after == (out / "control.ledger").read_bytes()
        assert record(repo) == "unchanged" and path.read_bytes() == after
    else:
        assert after == before


def run():
    selected = (out / "selected/end.json").read_bytes()
    names = list(read("challenges")) + "mode manifest receipt verdict conflict no-selection failed-retry".split()
    for name in names:
        row = read(name)
        current.write_bytes(selected)
        if name == "failed-retry":
            current.write_bytes((out / "retry/end.json").read_bytes())
        if name == "no-selection":
            current.unlink()
        repo = root / name
        git(root, "clone", "-q", "-b", "trials/" + name, out / "trials.bundle", repo)
        git(repo, "branch", "main", row["base"])
        assert replay(guard, repo, row["commit"]) == row["guard"]
        check_record(repo, row)
        print(name, "ok")
    current.write_bytes(selected)
    for name, row in read("guards").items():
        assert replay(guard, root / "control", row["commit"]) == row["guard"]
        print(name, "ok")


if __name__ == "__main__":
    run()
