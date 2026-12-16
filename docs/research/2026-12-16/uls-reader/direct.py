"""Display the eight frozen calls for manual inspection without the stage key."""
from hashlib import sha256
from pathlib import Path
import json
import random

sample = ["E/silent", "F/clean-missing", "G/added", "G/fixed", "G/old", "G/early",
          "G/late", "G/recover"]
random.Random(492).shuffle(sample)
used = set()


def fetch(p):
    used.add(p)
    return p.read_bytes()


def read(p):
    return json.loads(fetch(p))


for i, case in enumerate(sample):
    study, name = case.split("/")
    stage = Path(study, "logs", name)
    folder = next(p.parent for p in sorted(stage.glob("*/call.json"))
                  if "/step-run/w1/" in json.loads(p.read_bytes())["cwd"])
    (Path("sample.key")).open("a").write(str(folder) + "\n")
    call = read(folder / "call.json")
    source = read(stage / ("step-run-w1.json" if study == "E" else "inputs.json"))
    print(i + 1, sorted(p for p in source if p.endswith(".test.ts")))
    cwd = call["cwd"]
    start, end = call["start"] // 10**6, call["end"] // 10**6
    outer = json.loads(fetch(stage / "log"))
    assert outer[2] <= call["start"] < call["end"] <= outer[3]
    print(" interval", outer[2] // 10**6, start, end)
    if (folder / "preflight.json").exists():
        data = fetch(stage / (read(folder / "preflight.json")["build"] + ".json"))
        build = json.loads(data)
        print(" build", build["started"], build["ended"], "same worker", build["cwd"] == cwd,
              "digest verified", sha256(data).hexdigest() == call["files"]["dist/.emit.json"])
        print(" roots", [p for p in build["roots"] if p.endswith(".test.ts")])
        for path, digest in build["tests"].items():
            print(" emitted", path, digest)
    if (folder / "load.jsonl").exists():
        for row in fetch(folder / "load.jsonl").splitlines():
            pid, event, *args = json.loads(row)
            if event == "load" and args[0].endswith(".test.js"):
                print(" loaded", pid, *args)
    for p in sorted(folder.glob("v8/*.json")):
        for script in read(p)["result"]:
            if script["url"].endswith(".test.js"):
                rel = script["url"].removeprefix("file://" + cwd + "/")
                print(" V8", *p.name.split("-")[1:3], rel, script["functions"][0]["ranges"][0])
print("Distinct files and bytes excluding sample selection", len(used), sum(p.stat().st_size for p in used))
