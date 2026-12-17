from live import *

assert git(tree, "branch", "--show-current") == "pub-stale"
assert not git(tree, "status", "--porcelain")
assert git(tree, "rev-parse", "HEAD") == git(tree, "rev-parse", "main")
candidate = read(logs / "repair.selection")["candidate"]
assert git(tree, "rev-parse", "HEAD~1") == candidate
assert not (tree / ledger).exists()
invoke("guard-stale", tree, guard + [git(tree, "rev-parse", "HEAD")], 1)
git(tree, "branch", "-f", "main", candidate)
git(tree, "switch", "-q", "main")
for key in tests[tests.index("stale") + 1:]:
    branch(key)
git(tree, "bundle", "create", str(logs / "repair.bundle"), "--branches")
transfer()
interrupted()
