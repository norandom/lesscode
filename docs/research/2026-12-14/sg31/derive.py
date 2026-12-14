"""Recognize two closed Rust loop layouts and emit their projected behavior."""
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Fold:
    side: str
    slot: int
    operation: str


# Only the two update loops are variable. The declarations, readers, final
# concatenation, reporting and all outside helpers must match an audited layout.
LOOP = re.compile(r"    for (\w+) in (baseline|candidate) \{\n        ([^\n]+)\n    \}\n")
START = "pub fn verify_stream_preservation("


def split(source):
    start = source.index(START)
    first = source.index("    for ", start)
    matches = []
    end = first
    for _ in range(2):
        match = LOOP.match(source, end)
        if not match:
            raise ValueError("unrecognized update loop")
        matches.append(match)
        end = match.end()
    return source[:first], matches, source[end:]


def derive(source, layouts):
    prefix, loops, suffix = split(source)
    layout = next((name for name, frame in layouts.items() if frame == (prefix, suffix)), None)
    if layout is None:
        raise ValueError("unrecognized enclosing source")
    folds = []
    for loop in loops:
        event, side, statement = loop.groups()
        receiver = rf"\.entry\(&{event}\.sink\)\.or_default\(\)"
        if layout == "vectors":
            call = re.fullmatch(r"(base_by_sink|cand_by_sink)" + receiver
                                + rf"\.push\(&{event}\.payload\);", statement)
            if call:
                folds.append(Fold(side, int(call[1] == "cand_by_sink"), "collect"))
                continue
        else:
            call = re.fullmatch("text_by_sink" + receiver + rf"\.([01])\."
                                + rf"(push_str\(&|insert_str\(0, &){event}\.payload\);", statement)
            if call:
                folds.append(Fold(side, int(call[1]), "append" if call[2].startswith("push") else "prepend"))
                continue
        raise ValueError("unrecognized update statement")
    return folds


def encode(folds):
    slots = [[], []]
    hits = []
    for fold in folds:
        for i in range(3):
            key = fold.side + str(i)
            hits.append(key)
            fragment = f'(ite {key} p{key} "")'
            if fold.operation == "prepend":
                slots[fold.slot].insert(0, fragment)
            else:
                slots[fold.slot].append(fragment)
    return ["(or " + " ".join(hits) + ")"] + [
        '(str.++ "" ' + " ".join(parts) + ")" if parts else '""' for parts in slots]


def query(original, replacement, concrete=False):
    keys = [side + str(i) for side in ("baseline", "candidate") for i in range(3)]
    lines = ["(set-logic ALL)"]
    for key in keys:
        lines.extend([f"(declare-const {key} Bool)", f"(declare-const p{key} String)"])
        if concrete:
            lines.append(f'(assert (or (= p{key} "a") (= p{key} "b")))')
    differences = [f"(distinct {a} {b})" for a, b in zip(encode(original), encode(replacement))]
    lines.extend(["(assert (or " + " ".join(differences) + "))", "(check-sat)"])
    if concrete:
        lines.append("(get-value (" + " ".join(keys + ["p"+key for key in keys]) + "))")
    return "\n".join(lines) + "\n"
