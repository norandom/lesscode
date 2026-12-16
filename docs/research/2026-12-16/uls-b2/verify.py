"""Check both the original refusals and the line-selected follow-up."""
import json
from pathlib import Path

if not __debug__:
    raise RuntimeError("assertions required")
obs = Path("observations")
statuses = list(obs.glob("*/*.status"))
assert len(statuses) == 12
for status in statuses:
    expected = "3" if status.stem == "discover" else "0"
    assert status.read_text().strip() == expected
for i, variant in enumerate(["original", "alias", "rebound"]):
    assert "ambiguous loads" in (obs / variant / "discover.err").read_text()
    assert Path(f"seed/{variant}.status").read_text().strip() == "0"
    result = json.loads(Path(f"seed/{variant}.out").read_bytes())
    assert result["review_required"] and not result["complete"]
    assert result["seed"]["owner"] == "Serializer" and result["seed"]["line"] == 330 + i
    edge, = [e for e in result["calls"]["outgoing"] if e["call"]["line"] == 336 + i]
    if i == 2:
        assert edge["resolver"] == "unresolved" and edge["target"] is None
    else:
        assert edge["resolver"] == "resolved" and edge["target"]["line"] == 11
        assert edge["target"]["file"] == "src/itsdangerous/encoding.py"
read = lambda name: (obs / name / "execute.out").read_bytes()
assert read("original") == read("alias") != read("rebound")
assert read("implicit") == read("explicit")
trees = []
for name in ["implicit", "explicit"]:
    scope = json.loads((obs / name / "scope.out").read_bytes())
    assert len([e for e in scope["edges"] if e[1] == "v4" and e[3] == "rng"]) == 2
    tree = {p.name: p.read_bytes() for p in (obs / name / "emitted/src").glob("*.js")}
    assert b"types.js" not in tree["v4.js"] and b"rng.js" in tree["v4.js"]
    trees.append(tree)
assert trees[0] == trees[1]
print("12 original commands and 3 located follow-ups verified")
