"""Fixture generator only. Never imported by the checker."""
from pathlib import Path
import json

root = Path("/trial")
base = (root / "reply/src/repair.rs").read_text()
start = base.index("            let reasons = &attempts[")
stop = base.index("\n        }", start)
clean = base[:start] + """            asked = repair_request(request, &reply.text, &attempts.last().unwrap().reasons);""" + base[stop:]


def edit(old, new):
    assert clean.count(old) == 1
    return clean.replace(old, new)


guard = "reply.stop == Stop::Complete &&"
check = "_ => check(&reply),"
arms = {
    "original": base,
    "repair": clean,
    "write": edit("        if passed {", """        if reply.text == "violet" { attempts.clear(); }
        if passed {"""),
    "skip": edit(check, 'Stop::Other(_) => unjudged(CUT_OFF),\n            ' + check),
    "branch": edit(guard, 'reply.text != "red" && ' + guard),
    "early": edit("        if passed {", """        if reply.output_tokens == 32 && !passed {
            return Outcome::Rejected { last: reply, attempts };
        }
        if passed {"""),
    "guard": edit(guard, "reply.stop != Stop::CutOff &&"),
}
(root / "variants.json").write_text(json.dumps(arms))
