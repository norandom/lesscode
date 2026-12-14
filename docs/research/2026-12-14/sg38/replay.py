"""Repeat all binary observations on the retained executables and solve each admitted pair again."""
from pathlib import Path
from campaign import read, save, out, root
from protect import digest
import json
import subprocess as sp
from lower import parse, effects, predict

summary={}
for path in sorted(out.glob("*/receipt.json")):
    folder=path.parent
    receipt=read(path)
    # Repeated checks have the same revision. Select the corresponding build by its bytes.
    matches=[p.parent for p in (root/"proofs").glob("*/receipt.json") if p.read_bytes()==path.read_bytes()]
    location=matches[0]
    words=read(folder/"inputs.json")
    data="".join(json.dumps(w)+"\n" for w in words).encode()
    records=read(folder/"observed.json")
    programs={}
    for side in ("base","step"):
        binary=location/(side+".exe")
        assert digest(binary)==receipt[side+"_binary"]
        again=sp.check_output([binary],input=data,timeout=15)
        assert [json.loads(row) for row in again.splitlines()]==records[side]
        if side=="base" and folder.name=="original":
            (out/"baseline-repeat.jsonl").write_bytes(again)
        if "solver" in receipt:
            source=(location/side/"src/repair.rs").read_bytes()
            _,ir=parse(source)
            programs[side]=ir
            assert ir==read(folder/(side+".ir.json"))
            assert [predict(ir,word) for word in words]==records[side]
    if programs:
        assert effects(programs["base"])==effects(programs["step"])
        answer=sp.check_output([root/"solver/usr/bin/z3","-T:10",folder/"query.smt2"],timeout=13)
        assert answer==(folder/"solver.out").read_bytes()
    summary[folder.name]=dict(checked=len(words),solver=receipt.get("solver","withheld"))
save(out/"replay.json",summary)
print("Replayed",len(summary),"pairs of Rust binaries, validated models and repeated all admitted queries.")
