from hashlib import sha256
import json
from pathlib import Path
import subprocess

assert __debug__
vectors = []


def encode(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False).encode()


def vector(name, value, expected=None):
    raw = encode(value)
    actual = sha256(raw).hexdigest()
    assert expected is None or actual == expected
    vectors.append([name, raw.hex(), actual])
    return actual


def unique(items):
    if len(dict(items)) != len(items):
        raise ValueError
    return dict(items)


def integer(text):
    if not -(2**63) <= int(text) < 2**63:
        raise ValueError
    return int(text)


def invalid(text):
    raise ValueError


def read(raw):
    try:
        v = json.loads(raw.decode("utf8"), object_pairs_hook=unique, parse_int=integer,
                       parse_float=invalid, parse_constant=invalid)
        if encode(v) == raw:
            return sha256(raw).hexdigest()
    except ValueError:
        pass
    return "refuse"


old = json.loads(Path("repair.evidence.json").read_bytes())["criteria"][0]["observation"]
for side in ("base", "step"):
    for i, ref in enumerate(old["shared"]["sides"][side]["references"]):
        for key, field in [("effects", "events"), ("loaded", "loaded")]:
            assert ref[key] == f"/{side}/calls/{i}/{field}"
            vector(ref[key], old[side]["calls"][i][field], ref[key + "_sha256"])
assert len(vectors) == 8
for name, pair in json.loads(Path("records.json").read_bytes()).items():
    rec = pair["record"]
    vector(name + "/loaded", rec["loaded"])
    for line, events in rec["calls"]:
        key = name + "/" + str(line)
        assert vector(key, events) != vector(key + "/reverse", events[::-1])
vector("unicode", {"🦄": "e\u0301", "\ue000": 'é"\\/', "a": "".join(map(chr, range(32)))})
vector("bounds", [-(2**63), 2**63 - 1, None, False, True, 0, [], {}])
for i, bad in enumerate([b'{"b":0,"a":1}', b'{"a":1,"a":1}', b'01', b'-0', b'1.0', b'1e1',
                         b'9223372036854775808', b'-9223372036854775809', b' true', b'null\n',
                         b'"\xff"', b'\xef\xbb\xbf[]', b'"\\u0061"', b'"\\ud800"', b'NaN']):
    vectors.append([f"invalid/{i}", bad.hex(), "refuse"])
wire = b''.join(encode(list(bytes.fromhex(h))) + b'\n' for _, h, _ in vectors)
rust = subprocess.check_output(["source/native/target/debug/examples/vectors"], input=wire).decode().splitlines()
assert len(rust) == len(vectors)
for (name, h, expected), actual in zip(vectors, rust):
    assert read(bytes.fromhex(h)) == actual == expected, (name, actual, expected)
Path("vectors.json").write_bytes(encode(vectors) + b'\n')
print(len(vectors), "matched including", rust.count("refuse"), "refusals")
