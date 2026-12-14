"""Recover the two append bindings in the paired-map reader's MIR."""
from collections import defaultdict
import re
from inspect_mir import LOCAL, MAP, VALUE, inspect, require


def joined(body):
    reader = inspect(body)
    defs = defaultdict(list)
    blocks = {}
    for block, contents in re.findall(r"^    (bb\d+): \{\n(.*?)^    \}", body, re.M | re.S):
        lines = [line.strip() for line in contents.splitlines()]
        blocks[block] = lines
        for line in lines:
            m = re.fullmatch(LOCAL + r" = (.*);", line)
            if m:
                defs[m[1]].append((m[2].split(" -> [",1)[0], block, line))

    updates = [var for var, entries in defs.items() if any(rhs.startswith("String::push_str(") for rhs, _, _ in entries)]
    require(len(updates) == 2, "expected two append sites")
    writers = []
    for update in updates:
        trace = []

        def follow(var, pattern):
            require(len(defs[var]) == 1, f"ambiguous definition for {var}")
            rhs, block, line = defs[var][0]
            m = re.fullmatch(pattern, rhs)
            require(m, f"unsupported definition of {var}: {rhs}")
            trace.append((block, line))
            return m.groups()

        def event_field(var):
            borrow, = follow(var, r"<String as Deref>::deref\(" + VALUE + r"\)")
            event, index = follow(borrow, r"&\(\(\*" + LOCAL + r"\)\.([01]): std::string::String\)")
            return event, int(index)

        target, payload = follow(update, r"String::push_str\(" + VALUE + ", " + VALUE + r"\)")
        pair, slot = follow(target, r"&mut \(\(\*" + LOCAL + r"\)\.([01]): std::string::String\)")
        entry, = follow(pair, r"std::collections::btree_map::Entry::<'_, &str, \(String, String\)>::or_default\(" + VALUE + r"\)")
        map_ref, key = follow(entry, MAP + r"::entry\(" + VALUE + ", " + VALUE + r"\)")
        owner, = follow(map_ref, "&mut " + LOCAL)
        require(owner == reader["map"], "reader and writer use different maps")
        event, key_field = event_field(key)
        payload_event, payload_field = event_field(payload)
        require(event == payload_event, "key and payload belong to different events")
        option, = follow(event, r"copy \(\(" + LOCAL + r" as Some\)\.0: &stream_monitor::StreamEvent\)")
        iter_ref, = follow(option, r"<std::slice::Iter<'_, StreamEvent> as Iterator>::next\(" + VALUE + r"\)")
        iterator, = follow(iter_ref, "&mut " + LOCAL)
        created, = follow(iterator, "move " + LOCAL)
        arg, = follow(created, r"<&\[StreamEvent\] as IntoIterator>::into_iter\(" + VALUE + r"\)")
        require(arg in ("_1","_2"), "unsupported source slice")
        # From Iterator::next, take the Some edge. Every statement through
        # the append and back to the loop head must belong to this slice.
        head = defs[option][0][1]
        branch = re.search(r"return: (bb\d+)", blocks[head][-1])[1]
        dispatch = blocks[branch]
        require(len(dispatch)==2, "unexpected iterator dispatch")
        disc = re.fullmatch(LOCAL + r" = discriminant\(" + option + r"\);", dispatch[0])
        require(disc, "unexpected iterator discriminant")
        edge = re.fullmatch(r"switchInt\(move "+disc[1]+r"\) -> \[0: (bb\d+), 1: (bb\d+), otherwise: bb\d+\];", dispatch[1])
        require(edge, "unexpected iterator switch")
        exit_block, block = edge.groups()
        seen = set()
        visited_update = False
        while block != head:
            require(block in blocks and block not in seen, "unsupported writer loop")
            seen.add(block)
            for line in blocks[block]:
                require((block,line) in trace or re.fullmatch(r"goto -> bb\d+;",line),
                        f"unmodeled writer statement: {line}")
            visited_update |= block == defs[update][0][1]
            last = blocks[block][-1]
            dest = re.search(r" -> \[return: (bb\d+), unwind", last) or re.fullmatch(r"goto -> (bb\d+);",last)
            require(dest, "no unique writer successor")
            block = dest[1]
        require(visited_update, "append bypassed")
        writers.append(dict(input=int(arg[1:]),key=key_field,payload=payload_field,slot=int(slot),
                            map=owner,entry_block=defs[created][0][1],exit_block=exit_block,
                            path=[f"{label} {line}" for label,line in trace]))
    if writers[1]["exit_block"] == writers[0]["entry_block"]:
        writers.reverse()
    require(writers[0]["exit_block"] == writers[1]["entry_block"], "unsupported writer ordering")
    return dict(writers=writers,reader=reader)
