"""Trace the binding slice in rustc 1.98.1's textual MIR for the paired-map reader."""
from collections import defaultdict
import re


class Unsupported(ValueError):
    pass


def require(condition, detail):
    if not condition:
        raise Unsupported(detail)


def function(mir, name):
    bodies = re.findall(r"^fn " + name + r"\(.*?^\}", mir, re.M | re.S)
    require(len(bodies) == 1, f"expected one {name} body")
    return bodies[0]


LOCAL = r"(_\d+)"
VALUE = r"(?:copy|move) " + LOCAL
PAIR = r"\(std::string::String, std::string::String\)"
ITEM = r"\(\(" + LOCAL + r" as Some\)\.0: \(&str, " + PAIR + r"\)\)"
MAP = r"BTreeMap::<&str, \(String, String\)>"


def inspect(body):
    definitions = defaultdict(list)
    blocks = {}
    for block, contents in re.findall(r"^    (bb\d+): \{\n(.*?)^    \}", body, re.M | re.S):
        lines = [line.strip() for line in contents.splitlines()]
        blocks[block] = lines
        for line in lines:
            match = re.fullmatch(LOCAL + r" = (.*);", line)
            if match:
                rhs = match[2].split(" -> [", 1)[0]
                definitions[match[1]].append((rhs, block, line))

    trace = []
    used = set()

    def follow(local, pattern):
        entries = definitions[local]
        require(len(entries) == 1, f"nonunique definition for {local}")
        rhs, block, line = entries[0]
        match = re.fullmatch(pattern, rhs)
        require(match, f"unsupported definition of {local}: {rhs}")
        trace.append(f"{block} {line}")
        used.add((block, line))
        return match.groups()

    def unique_call(prefix):
        sites = [local for local, entries in definitions.items()
                 if any(rhs.startswith(prefix) for rhs, _, _ in entries)]
        require(len(sites) == 1, f"expected one {prefix} site")
        return sites[0]

    report = unique_call("check_sink_content(")
    sink, left, right, flag, output = follow(report, r"check_sink_content\(" + ", ".join([VALUE]*5) + r"\)")
    item, = follow(sink, r"copy \(" + ITEM + r"\.0: &str\)")
    start = definitions[sink][0][1]
    slots = []
    for arg in (left, right):
        borrow, = follow(arg, r"<String as Deref>::deref\(" + VALUE + r"\)")
        string, = follow(borrow, "&" + LOCAL)
        source, slot = follow(string, r"move \(\(" + ITEM + r"\.1: " + PAIR + r"\)\.([01]): std::string::String\)")
        require(source == item, "reader uses a different iterator item")
        slots.append(int(slot))

    receiver, key = follow(flag, r"BTreeSet::<String>::contains::<str>\(" + VALUE + ", " + VALUE + r"\)")
    require(key == sink, "contract lookup uses another key")
    follow(receiver, r"&\(\(\*_3\)\.1: std::collections::BTreeSet<std::string::String>\)")
    findings, = follow(output, "&mut " + LOCAL)
    follow(findings, r"Vec::<StreamDivergence>::new\(\)")
    follow("_0", "move " + re.escape(findings))

    iterator_ref, = follow(item, r"<std::collections::btree_map::IntoIter<&str, \(String, String\)> as Iterator>::next\(" + VALUE + r"\)")
    iterator, = follow(iterator_ref, "&mut " + LOCAL)
    created, = follow(iterator, "move " + LOCAL)
    consumed, = follow(created, r"<BTreeMap<&str, \(String, String\)> as IntoIterator>::into_iter\(" + VALUE + r"\)")
    source_map = consumed
    chain = set()
    while len(definitions[source_map]) == 1 and re.fullmatch("move " + LOCAL, definitions[source_map][0][0]):
        require(source_map not in chain, "cyclic map moves")
        chain.add(source_map)
        source_map, = follow(source_map, "move " + LOCAL)
    follow(source_map, MAP + r"::new\(\)")
    entries = [local for local, decl in definitions.items()
               if any(">::entry(" in rhs for rhs, _, _ in decl)]
    require(len(entries) == 2, "expected two writer entry calls")
    for local in entries:
        receiver, _ = follow(local, MAP + r"::entry\(" + VALUE + ", " + VALUE + r"\)")
        writer, = follow(receiver, "&mut " + LOCAL)
        require(writer == source_map, "reader consumes a different map")

    require(slots == [0, 1], f"reporter receives tuple slots {slots}")
    # Disallow an unexamined call, mutation or branch between item destructuring
    # and reporting. Follow only the normal return edge of each recognized call.
    block = start
    seen = set()
    while True:
        require(block not in seen and block in blocks, "unsupported reader control flow")
        seen.add(block)
        lines = blocks[block]
        for line in lines:
            require((block, line) in used, f"unmodeled reader statement: {line}")
        if block == definitions[report][0][1]:
            break
        edge = re.search(r" -> \[return: (bb\d+), unwind", lines[-1])
        require(edge, "unsupported reader edge")
        block = edge[1]
    return {"map": source_map, "item": item, "report_slots": slots, "path": trace}
