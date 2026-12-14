"""Generate bounded grouping comparisons from extracted records only."""
import json
from pathlib import Path
import subprocess as sp
import sys

def either(terms):
    return "(or false "+" ".join(terms)+")"

def compare(left,right):
    lines=["(set-logic ALL)","(declare-const sink String)"]
    for side in (1,2):
        for i in range(3):
            for prefix,kind in [("on","Bool"),("key","String"),("text","String")]:
                lines.append(f"(declare-const {prefix}{side}_{i} {kind})")
    def lower(bindings,label):
        vectors="reads" in bindings
        hits={}
        pieces={}
        for w in bindings["writers"]:
            owner=w["map"] if vectors else w["slot"]
            hits.setdefault(owner,[])
            pieces.setdefault(owner,[])
            for i in range(3):
                suffix=f'{w["input"]}_{i}'
                fields=["key"+suffix,"text"+suffix]
                hit=f'(and on{suffix} (= sink {fields[w["key"]]}))'
                payload=fields[w["payload"]]
                hits[owner].append(hit)
                if vectors:
                    pieces[owner].append(f'(ite {hit} {payload} "")')
                else:
                    prev=pieces[owner][-1] if pieces[owner] else '""'
                    acc=f"{label}_{owner}_{len(pieces[owner])}"
                    lines.append(f"(define-fun {acc} () String (ite {hit} (str.++ {prev} {payload}) {prev}))")
                    pieces[owner].append(acc)
        if vectors:
            assert all(r["missing"]=="" and r["present"]=="concat" for r in bindings["reads"])
            has=either([h for m in bindings["keys"] for h in hits[m]])
            texts=['(str.++ "" '+" ".join(pieces[r["map"]])+")" for r in bindings["reads"]]
        else:
            has=either([h for group in hits.values() for h in group])
            texts=[pieces[k][-1] if pieces.get(k) else '""' for k in bindings["reader"]["report_slots"]]
        return has,texts
    a,at=lower(left,"a")
    b,bt=lower(right,"b")
    lines.extend([f"(assert (or (distinct {a} {b}) (and {a} {b} (or (distinct {at[0]} {bt[0]}) (distinct {at[1]} {bt[1]})))))","(check-sat)"])
    return "\n".join(lines)+"\n"

if __name__=="__main__":
    root=Path(sys.argv[1])
    rows=json.loads((root/"results.json").read_text())
    for name in ("original","renamed","payload","keys","lookup"):
        path=root/(name+"-vs-candidate.smt2")
        path.write_text(compare(rows[name]["bindings"],rows["candidate"]["bindings"]))
        answer=sp.check_output([sys.argv[2],"-T:10",path],text=True).strip()
        path.with_suffix(".out").write_text(answer+"\n")
        print(name,answer,flush=True)
        assert answer==("unsat" if name in ("original","renamed") else "sat")
        if answer=="sat":
            # Constrain the query to a public counterexample observed in the compiled trial.
            word=rows[name]["witness"]
            before,after=rows[name]["before"],rows[name]["after"]
            assert before!=after
            concrete=[]
            for side,events in enumerate(word,1):
                for i in range(3):
                    suffix=f"{side}_{i}"
                    if i>=len(events):
                        concrete.append(f"(assert (not on{suffix}))")
                        continue
                    event=events[i]
                    concrete.append(f"(assert on{suffix})")
                    for sym,field in [("key","sink"),("text","payload")]:
                        value=event[field]
                        assert value in ("x","y","","a")
                        concrete.append(f'(assert (= {sym}{suffix} "{value}"))')
            replay=path.with_name(name+"-public-witness.smt2")
            replay.write_text(path.read_text().replace("(check-sat)","\n".join(concrete+["(check-sat)","(get-value (sink))"])))
            reply=sp.check_output([sys.argv[2],"-T:10",replay],text=True)
            assert reply.splitlines()[0]=="sat"
            replay.with_suffix(".out").write_text(reply)
