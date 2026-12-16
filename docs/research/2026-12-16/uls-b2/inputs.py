"""Generate one message per comparison from the unmodified R300 receipts."""
import copy
import hashlib
import json
from pathlib import Path

kit = Path(__file__).parent
manifest = Path("inputs.sha256").read_text().splitlines()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read(lang, arm, mode="sample"):
    path = Path("results", f"{lang}-{arm}-arms-{mode}")
    assert (path / "status").read_text() == "0\n"
    sources = [s for s in manifest if f"  arms/{lang}/{arm}/" in s]
    assert sources
    raw = (path / "out").read_bytes()
    identity = dict(run=path.name, sources=digest("\n".join(sources).encode()), stdout=digest(raw))
    return dict(identity=identity, events=raw.decode().splitlines(keepends=True),
                binding=binding, gap=gap)


def send(tag, observation, expected=None):
    key = f"{lang}/{tag}"
    print(json.dumps(dict(case=key, reference=reference, observed=observation,
                          expected_identity=expected or observation["identity"], step=step)))


names = dict(py="python", ts="typescript", js="javascript", java="java", rs="rust")
for lang, site in json.loads((kit / "sites.json").read_text()).items():
    dispatch = site.pop("dispatch")
    gap = dict(location=dispatch, reason="unresolved provider",
               alternatives=site.pop("providers"), affects=site.pop("affects"))
    binding = {}
    for key in ["use", "definition", "other", "also"]:
        if key in site:
            file, number = site[key].split(":")
            text = (Path("cases", lang, file)).read_text().splitlines()[int(number) - 1]
            assert site["name"] in text
    binding.update(site)
    step = dict(step="probe", spec="research", branch="local", base="HEAD",
                language=names[lang], scope=[site["use"].split(":")[0]], test=["unused"],
                outputs=dict(verdict="v", evidence="e", ledger="l"))
    reference = read(lang, "base")
    for arm in ["base", "equivalent", "restored", "fault"] + (["line"] if lang == "java" else []):
        send(arm, read(lang, arm))
    send("challenge", read(lang, "base", "challenge"))
    send("swap", read(lang, "restored"), reference["identity"])
    for tag in ["reverse", "truncate", "join", "wrong-definition", "lost-provider"]:
        changed = copy.deepcopy(reference)
        events = changed["events"]
        if tag == "reverse":
            events[-2:] = events[-2:][::-1]
        elif tag == "truncate":
            events.pop()
        elif tag == "join":
            events[-2:] = ["".join(events[-2:])]
        elif tag == "wrong-definition":
            changed["binding"]["definition"] = binding["other"]
        else:
            changed["gap"]["alternatives"].pop()
        send(tag, changed, reference["identity"])
