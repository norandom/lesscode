"""Alter the public request consistently across the complete equality relation."""
import json
from bind import encode, out, require, sha
from validate import verify_outputs


def challenge_replay(raw, native, proof, baseline, judge):
    bad = dict(raw)
    for name in ("observed.json", "predicted.json", "values.json"):
        bad[name] = raw[name].replace(b'"system": "pick"', b'"system": "wrong"')
        require(bad[name] != raw[name], name)
    repeat = baseline.replace(b'"system":"pick"', b'"system":"wrong"')
    rows = json.loads(bad["observed.json"])
    require(rows == json.loads(bad["predicted.json"]), "prediction control")
    require(rows["base"] == rows["step"] == list(map(json.loads, repeat.splitlines())), "repeat control")
    result = judge(verify_outputs, bad, native, proof, repeat)
    require(result == "refused replay base history 0 [0]", result)
    fake = dict(raw, **{"query.smt2": b"(assert false)\n(check-sat)\n"})
    query = judge(verify_outputs, fake, native, proof, baseline)
    require(query == "refused difference query", query)
    changes = {k: sha(v) for k, v in bad.items() if v != raw[k]}
    changes["baseline.jsonl"] = sha(repeat)
    row = dict(wrong=result, query=query, changed=changes, input=[0],
               submitted=rows["base"][0], actual=json.loads(raw["observed.json"])["base"][0])
    (out / "replay-controls.json").write_bytes(encode(row))
    print(result, query, flush=True)
