from cases import *
from contextlib import redirect_stdout
from io import StringIO

prior = root / "r315/records"
historical = {"old-" + k: int(k not in ("repair", "substitute")) for k in legacy}
historical.update({"prev-repair": 0, "prev-substitute": 1})
where = Path(".git/lesscode/observations") / digest(str(decl).encode()) / "expected.json"


if __name__ == "__main__":
    with redirect_stdout(StringIO()) as out:
        build()
    assert out.getvalue() == Path("/kit/heads.txt").read_text()
    for arm in controls:
        tree = case(arm)
        d = read(tree / decl)
        d["observation_v1"]["select_run"] = True
        (tree / decl).write_text(json.dumps(d, indent=2))
        commit(tree, "Select this observation run")
        assert git(tree, "diff", "--name-only", "HEAD~1", "HEAD") == str(decl)
        print(arm, git(tree, "rev-parse", "HEAD"), digest((tree / decl).read_bytes()))
    for key in historical:
        if key.startswith("prev-"):
            git(root, "clone", "-qb", "main", str(prior / (key[5:] + ".bundle")), str(case(key)))
        print(key, git(case(key), "rev-parse", "HEAD"))
