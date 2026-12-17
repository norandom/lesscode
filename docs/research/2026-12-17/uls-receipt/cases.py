from study import *

old = root / "prior/records"
extra = "missing"
controls = arms + [extra]
legacy = ["fault", "protected", "repair", "stale", "substitute"]
changes = ["stale", "absent", "no-verdict", "substitute", "passing", "bytes",
           "unbound", "version", "revision", "status", "output", "disk", "rescue"]


def case(name):
    return root / "cases" / name


def build():
    original = (root / "prior/heads.txt").read_text().splitlines()
    for arm, line in zip(arms, original, strict=True):
        prepare(arm)
        assert git(case(arm), "rev-parse", "HEAD") == line.split()[1]
    git(root, "clone", "-qb", "main", str(case("original")), str(case(extra)))
    for arm in controls:
        tree = case(arm)
        d = read(tree / decl)
        d["observation_v1"] = dict(report="cursor.json", reference="tests/reference.txt")
        if arm == extra:
            d["criteria"][0]["command"] = ["python3", "-I", "-B", "-c", "pass"]
        (tree / decl).write_text(json.dumps(d, indent=2))
        commit(tree, "Request observation v1")
        assert git(tree, "diff", "--name-only", "HEAD~1", "HEAD") == str(decl)
        print(arm, git(tree, "rev-parse", "HEAD"), digest((tree / decl).read_bytes()))
    for key in legacy:
        tree = case("old-" + key)
        git(root, "clone", "-qb", "main", str(old / (key + ".bundle")), str(tree))
        print("old-" + key, git(tree, "rev-parse", "HEAD"))


if __name__ == "__main__":
    build()
