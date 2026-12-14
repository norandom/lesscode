"""Score the two predeclared SG21 arms from sealed generation and replay receipts."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import random
import re
from statistics import mean, median
import tarfile


CONTROL = "guided-hybrid"
TREATMENT = "guided-hybrid-training"
ARMS = (CONTROL, TREATMENT)
FAULTS = ("refusal", "cutoff", "limit", "error_history", "first_admitted", "output_tokens")
WIDTH = 7
SEEDS = range(20)
CHARGE_CAP = 64
TIME_CAP = 30_000_000
SG20 = Path(__file__).resolve().parents[1] / "sg20" / "receipts.tar.xz"
SG20_DIGEST = "975b81563460383c9abb2a2962aa981a48f35dcfeeaf884a31a592e77a9d30c4"


def require(condition, label):
    if not condition:
        raise ValueError(f"Invalid evidence: {label}")


def read_json(path):
    return json.loads(path.read_bytes())


def seal_check(payload, seal_path):
    digest = sha256(payload).hexdigest()
    require(digest == seal_path.read_text().strip(), seal_path.name)
    return digest


def digest_text(value):
    return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def expected_prefix(word):
    stop = next((i + 1 for i, event in enumerate(word) if event in "034"), WIDTH)
    return word[:stop]


def canonical_words():
    terminal = {
        ("".join(prefix) + stop).ljust(WIDTH, "0")
        for depth in range(WIDTH)
        for prefix in product("12", repeat=depth)
        for stop in "034"
    }
    return terminal | {"".join(prefix) for prefix in product("12", repeat=WIDTH)}


def features(trace):
    return {(i, int(trace[i - 1]) if i else 0, int(event)) for i, event in enumerate(trace)}


def verify_query(row, results):
    stem = f"{row['arm']}-{WIDTH}-{row['seed']}-{row['step']}"
    query = (results / "queries" / f"{stem}.smt2").read_text()
    response = (results / "queries" / f"{stem}.out").read_text()
    values = re.findall(r"\(e(\d+)\s+([0-4])\)", response)
    require("(check-sat)" in query and response.split()[:1] == ["sat"], stem)
    require([int(i) for i, _ in values] == list(range(WIDTH)), stem)
    require("".join(event for _, event in values) == row["word"], stem)


def verify_training_row(row, previous, training, location):
    value = row["training"]
    require(value["record"] == training[row["word"]], location)
    checks = value["checks"]
    require(value["reached"] == bool(checks) and value["reached"], location)
    require(len(checks) == len(row["trace"]), location)
    require(all(check["stored"] == checks[0]["computed"] for check in checks), location)
    require(all(check["computed"]["admitted"] == (event == "0")
                for check, event in zip(checks, row["trace"])), location)
    changed = any(check["computed"] != check["stored"] for check in checks)
    observable = value["record"] != row["record"]
    targeted = row["training_target"]
    require(changed == value["changed"] == observable == value["observable"] == targeted, location)
    if targeted:
        start = previous["training"]["checks"]
        retry = next(i for i in range(1, len(start)) if not start[i - 1]["computed"]["admitted"]
                     and not start[i]["computed"]["admitted"] and start[i]["computed"] == start[i]["stored"])
        goal = [retry, int(previous["trace"][retry - 1]), 0]
        require(row["goal"] == goal and row["parent"] == previous["word"], location)


def verify_search(rows, seed, arm, clean, training, results):
    trial = f"{arm} seed {seed}"
    charged = 0
    last_micros = 0
    parents, witnesses, seen = set(), set(), set()
    require([row["word"] for row in rows[:2]] == ["0" * WIDTH, "1" * WIDTH], trial)
    for step, row in enumerate(rows):
        location = f"{trial} step {step}"
        word = row["word"]
        trace = row["trace"]
        require(row["step"] == step and re.fullmatch(r"[0-4]{7}", word), location)
        require(trace == expected_prefix(word) and row["record"] == clean[word], location)
        require(last_micros <= row["micros"] <= TIME_CAP, location)
        last_micros = row["micros"]
        require((row["parent"] in parents) if step >= 2 else row["parent"] is None, location)
        require(row["from_witness"] == (row["parent"] in witnesses), location)
        has_training = arm == TREATMENT and step in (1, 2)
        require((row["training"] is not None) == has_training, location)
        require(row["training_target"] == (arm == TREATMENT and step == 2), location)
        if has_training:
            verify_training_row(row, rows[1], training, location)
        charged += int(step >= 2) + int(has_training)
        require(row["charge"] == int(step >= 2) + int(has_training), location)
        require(row["charged"] == charged <= CHARGE_CAP, location)
        observed = features(trace)
        if row["goal"] is not None:
            require(tuple(row["goal"]) in observed, location)
        if row["z3"]:
            require(step in (34, 50) and row["goal"] is not None, location)
            verify_query(row, results)
        require(row["admitted"] == (step < 2 or bool(observed - seen)), location)
        seen.update(observed)
        if row["admitted"]:
            parents.add(word)
            if row["z3"]:
                witnesses.add(word)
    require(charged == CHARGE_CAP and len(rows) == CHARGE_CAP + 2 - 2 * (arm == TREATMENT), trial)


def verify_control(groups):
    require(sha256(SG20.read_bytes()).hexdigest() == SG20_DIGEST, "SG20 archive digest")
    with tarfile.open(SG20) as archive:
        reference = [row for row in map(json.loads, archive.extractfile("results/streams.jsonl"))
                     if row["n"] == WIDTH and row["arm"] == CONTROL]
    current = [row for seed in SEEDS for row in groups[CONTROL, seed]]
    require(len(current) == len(reference), "SG20 control length")
    for row, old in zip(current, reference):
        require(all(row[key] == value for key, value in old.items() if key != "micros"),
                f"SG20 control seed {row['seed']} step {row['step']}")
    return len(reference)


def first_hit(rows, clean, variant):
    first = next((row for row in rows if variant[row["word"]] != clean[row["word"]]), None)
    if first is None:
        return {"hit": False, "capped_charge": CHARGE_CAP, "capped_micros": TIME_CAP}
    return {
        "hit": True,
        "step": first["step"],
        "word": first["word"],
        # A training execution in the same row follows the clean observation.
        "capped_charge": first["charged"] - int(first["training"] is not None),
        "capped_micros": first["micros"],
    }


def score_search(rows, clean, variants):
    traces = {row["trace"] for row in rows}
    transitions = set().union(*(features(trace) for trace in traces))
    hits = {fault: first_hit(rows, clean, variants[fault]) for fault in FAULTS}
    return {
        "faults": sum(hit["hit"] for hit in hits.values()),
        "first_hits": hits,
        "cells": len({(i, event) for i, _, event in transitions}),
        "transitions": len(transitions),
        "prefixes": len(traces),
        "duplicates": len(rows) - len({row["word"] for row in rows}),
        "clean_cases": len(rows),
        "training_cases": sum(row["training"] is not None for row in rows),
        "queries": sum(row["z3"] for row in rows),
        "micros": rows[-1]["micros"],
    }


def summarize(per_seed):
    metrics = ("cells", "transitions", "prefixes", "duplicates", "micros")
    return {
        "mean_faults": mean(row["faults"] for row in per_seed),
        "all_faults_seeds": sum(row["faults"] == len(FAULTS) for row in per_seed),
        "faults_histogram": dict(sorted(Counter(row["faults"] for row in per_seed).items())),
        "clean_cases": sum(row["clean_cases"] for row in per_seed),
        "training_cases": sum(row["training_cases"] for row in per_seed),
        "queries": sum(row["queries"] for row in per_seed),
        **{f"median_{key}": median(row[key] for row in per_seed) for key in metrics},
        "per_fault": {
            fault: summarize_hits([row["first_hits"][fault] for row in per_seed]) for fault in FAULTS
        },
    }


def summarize_hits(hits):
    return {
        "hits": sum(hit["hit"] for hit in hits),
        "shared_start_hits": sum(hit.get("step", 2) < 2 for hit in hits),
        "median_capped_charge": median(hit["capped_charge"] for hit in hits),
        "median_capped_micros": median(hit["capped_micros"] for hit in hits),
    }


def paired_utility(scores):
    deltas = [scores[TREATMENT][seed]["faults"] - scores[CONTROL][seed]["faults"] for seed in SEEDS]
    rng = random.Random(251)
    scale = 100 / len(FAULTS)
    bootstrap = sorted(mean(rng.choices(deltas, k=len(SEEDS))) for _ in range(10_000))
    return {
        "fault_count_differences_by_seed": deltas,
        "percentage_points": round(mean(deltas) * scale, 2),
        "95pct_interval_points": [round(bootstrap[i] * scale, 2) for i in (249, 9749)],
        "meets_detection_threshold": mean(deltas) * scale >= 10 and bootstrap[249] > 0,
    }


def generation(results):
    stream = (results / "streams.jsonl").read_bytes()
    sealed = seal_check(stream, results / "stream.sha256")
    rows = [json.loads(line) for line in stream.splitlines()]
    require(all(row["n"] == WIDTH for row in rows), "scope")
    groups = {(arm, seed): list(run) for (arm, seed), run in groupby(rows, lambda r: (r["arm"], r["seed"]))}
    expected_order = [(ARMS[(seed + offset) % 2], seed) for seed in SEEDS for offset in range(2)]
    require(list(groups) == expected_order and sum(map(len, groups.values())) == len(rows), "paired search order")
    return sealed, groups


def audit(results):
    sealed, groups = generation(results)
    matched = verify_control(groups)
    offline = read_json(results / "offline.json")
    clean = offline["clean"]
    training = read_json(results / "training.json")
    require(offline.keys() == {"clean", "equivalent", *FAULTS}, "frozen variant set")
    require(all(v.keys() == clean.keys() for v in offline.values()), "offline input sets")
    require(all(digest_text(h) for v in offline.values() for h in v.values()), "offline hashes")
    require(offline["equivalent"] == clean, "equivalent control")
    canonical = canonical_words()
    online = {row["word"] for rows in groups.values() for row in rows}
    require(len(canonical) == 509 and canonical | online <= clean.keys(), "fresh replay breadth")
    require(canonical | online <= training.keys() and all(map(digest_text, training.values())), "training census")

    signatures = {fault: {w for w in canonical if offline[fault][w] != clean[w]} for fault in FAULTS}
    require(all(signatures.values()), "every held-out fault is observable")
    require(len({frozenset(s) for s in signatures.values()}) == len(FAULTS), "duplicate held-out faults")
    training_signature = {w for w in canonical if training[w] != clean[w]}
    require(training_signature and training_signature not in signatures.values(), "training disjointness")

    scores = {}
    for arm in ARMS:
        scores[arm] = {}
        for seed in SEEDS:
            verify_search(groups[arm, seed], seed, arm, clean, training, results)
            scores[arm][seed] = score_search(groups[arm, seed], clean, offline)

    return {
        "stream_sha256": sealed,
        "offline_sha256": sha256((results / "offline.json").read_bytes()).hexdigest(),
        "training_sha256": sha256((results / "training.json").read_bytes()).hexdigest(),
        "timing_basis": "Row-end timings include any subsequent training execution in the same row.",
        "sg20_control_rows_matched": matched,
        "canonical_words": len(canonical),
        "online_words": len(online),
        "replayed_words_per_held_out_variant": len(clean),
        "held_out_canonical_detections": {fault: len(s) for fault, s in signatures.items()},
        "training_canonical_detections": len(training_signature),
        "training_disjointness_witnesses": {
            fault: min(training_signature ^ signature) for fault, signature in signatures.items()
        },
        "arms": {arm: summarize(list(by_seed.values())) for arm, by_seed in scores.items()},
        "paired_training_minus_control": paired_utility(scores),
        "per_seed": scores,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("results", type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.results), indent=2))
