"""Generate pairs only for the frozen SG22 Rust stream comparison driver."""
import hashlib
import json
import random
import re
import subprocess
from contextlib import contextmanager
from pathlib import Path

SINKS = "xyz"
PAYLOADS = ["", "a", "aa", "a\n", "é"]
CELLS = [(s, b, c, p) for s in range(3) for b in range(4) for c in range(4)
         for p in (range(5) if c else [-1])]


@contextmanager
def process(path):
    with subprocess.Popen([path], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as child:
        try:
            yield child
        finally:
            child.stdin.close()
            assert child.wait(timeout=10) == 0


def exchange(child, line):
    child.stdin.write(line + "\n")
    child.stdin.flush()
    reply = child.stdout.readline()
    assert reply.endswith("\n")
    return reply.rstrip("\n")


def wire(word):
    return [[dict(seq=i, sink=SINKS[e // 5], payload=PAYLOADS[e % 5])
             for i, e in enumerate(side, 1)] for side in word]


def cells(word):
    for s in range(3):
        base, cand = [[e for e in side if e // 5 == s] for side in word]
        yield s, len(base), len(cand), cand[-1] % 5 if cand else -1


def guide(parent, goal, rng):
    s, b, c, p = goal
    word = []
    for side, count in zip(parent, (b, c)):
        other = [e for e in side if e // 5 != s][:3-count]
        own = [e for e in side if e // 5 == s][:count]
        while len(own) < count:
            own.append(s * 5 + rng.randrange(5))
        events = own + other
        rng.shuffle(events)
        word.append(events)
    if c:
        i = max(i for i, e in enumerate(word[1]) if e // 5 == s)
        word[1][i] = s * 5 + p
    return word


def mutate(parent, rng):
    word = [list(side) for side in parent]
    side = rng.choice(word)
    ops = (["append"] if len(side) < 3 else []) + (["delete", "change"] if side else [])
    op = rng.choice(ops)
    if op == "append":
        side.append(rng.randrange(15))
    elif op == "delete":
        side.pop(rng.randrange(len(side)))
    else:
        side[rng.randrange(len(side))] = rng.randrange(15)
    return word


def solve(goal, path):
    # Zero is padding. Positive symbol 1 + 5*sink + payload encodes an event.
    s, b, c, p = goal
    variables = [f"v{i}" for i in range(6)]
    terms = ["(set-logic QF_LIA)"]
    for i, v in enumerate(variables):
        terms += [f"(declare-const {v} Int)", f"(assert (and (<= 0 {v}) (<= {v} 15)))"]
        if i % 3:
            terms.append(f"(assert (=> (= v{i-1} 0) (= {v} 0)))")
    def at(v):
        return f"(and (<= {1+5*s} {v}) (<= {v} {5+5*s}))"
    for vs, count in [(variables[:3], b), (variables[3:], c)]:
        total = " ".join(f"(ite {at(v)} 1 0)" for v in vs)
        terms.append(f"(assert (= (+ {total}) {count}))")
    if c:
        for i in range(3, 6):
            last = " ".join([at(variables[i])] + [f"(not {at(v)})" for v in variables[i+1:]])
            terms.append(f"(assert (=> (and {last}) (= v{i} {1+5*s+p})))")
    terms += ["(check-sat)", "(get-value (" + " ".join(variables) + "))"]
    query = path.with_suffix(".smt2")
    query.write_text("\n".join(terms) + "\n")
    out = subprocess.check_output(["z3/usr/bin/z3", "-T:5", str(query)], text=True)
    path.with_suffix(".out").write_text(out)
    assert out.splitlines()[0] == "sat"
    model = dict(re.findall(r"\((v\d+) (\d+)\)", out))
    values = [int(model[v]) for v in variables]
    return [[v-1 for v in vs if v] for vs in (values[:3], values[3:])]


def trial(seed, arm, clean, training, queue, log):
    rng = random.Random(seed)
    seen, findings = set(), set()
    pending = None
    used = False
    for charge in range(-1, 65):
        parent = goal = None
        binary = clean
        if charge < 1:
            kind = "start"
            word = [[], []] if charge == -1 else [[1], [1]]
        elif pending:
            kind, parent, sink, previous = pending
            pending = None
            word = [list(side) for side in parent]
            if kind == "train":
                binary = training
            else:
                e = next(e for e in reversed(word[1]) if e // 5 == sink)
                if len(word[1]) == 3:
                    word[1].pop(0)
                word[1].append(e)
        else:
            parent = json.loads(exchange(queue, "next"))
            gaps = [cell for cell in CELLS if cell not in seen]
            if charge in (33, 49):
                goal = rng.choice(gaps)
                kind = "z3"
                word = solve(goal, Path(f"results/queries/{seed}-{arm}-{charge}"))
            elif charge % 4 and gaps:
                kind = "guided"
                goal = rng.choice(gaps)
                word = guide(parent, goal, rng)
            else:
                kind = "mutation"
                word = mutate(parent, rng)
        trace, response = exchange(binary, json.dumps(wire(word))).split("\t", 1)
        digest = hashlib.sha256(response.encode()).hexdigest()
        result = json.loads(response)
        observed = {(s, b, c, -1 if p is None else PAYLOADS.index(p))
                    for s, (b, c, p) in enumerate(json.loads(trace))}
        assert observed == set(cells(word))
        assert goal is None or goal in observed
        admitted = False
        if kind == "train":
            if digest != previous:
                pending = ("follow", word, sink, digest)
        else:
            public = {(r["sink"], r["kind"]) for r in result}
            admitted = charge < 1 or bool(observed-seen or public-findings)
            if admitted:
                assert exchange(queue, "add " + json.dumps(word)) == "ok"
            seen.update(observed)
            findings.update(public)
            if arm == "feedback" and not used and 0 < charge < 30:
                for s, b, c, _ in sorted(observed):
                    if c and not b and any(r["sink"] == SINKS[s] for r in result):
                        pending = ("train", word, s, digest)
                        used = True
                        break
        print(json.dumps(dict(seed=seed, arm=arm, charge=charge, kind=kind, word=word,
                              goal=goal, parent=parent, cells=sorted(observed), digest=digest, admitted=admitted)),
              file=log)


with open("results/streams.jsonl", "w") as log, process("./clean-trace") as clean:
    for seed in range(16300, 16320):
        arms = ["control", "feedback"][::1 if seed % 2 == 0 else -1]
        for arm in arms:
            with process("queue/target/debug/sg20-hybrid") as queue:
                if arm == "feedback":
                    with process("./training-trace") as training:
                        trial(seed, arm, clean, training, queue, log)
                else:
                    trial(seed, arm, clean, None, queue, log)
