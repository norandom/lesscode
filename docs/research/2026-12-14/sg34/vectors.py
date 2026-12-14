"""Trace vector-map accumulation, key enumeration and reporting in rustc 1.98.1 MIR."""
import re
from collections import defaultdict
from inspect_mir import LOCAL, VALUE, function, require

MAP = r"BTreeMap::<&str, Vec<&str>>"
KEYS = r"std::collections::btree_map::Keys<'_, &str, Vec<&str>>"
DEREF = r"<String as Deref>::deref\("
CLOSURE = r"(\{closure@[^}]+\})"


def closures(mir):
    return re.findall(r"^fn verify_stream_preservation::\{closure#\d+\}\(.*?^\}", mir, re.M | re.S)


def blocks(body):
    return dict(re.findall(r"^    (bb\d+): \{\n(.*?)^    \}", body, re.M | re.S))


def flow(body):
    # Compare only normal successors against the previously compiled loop structure.
    return {bb: re.findall(r"(?:return: |goto -> |\d+: |otherwise: )(bb\d+)", lines)
            for bb,lines in blocks(body).items()}


def extract(mir, control):
    body = function(mir,"verify_stream_preservation")
    defs = defaultdict(list)
    for bb, lines in blocks(body).items():
        for line in lines.splitlines():
            m = re.fullmatch(LOCAL+r" = (.*);",line.strip())
            if m:
                defs[m[1]].append((m[2].split(" -> [",1)[0],bb))
    trace = []
    traced = set()
    def follow(var,pattern):
        require(len(defs[var])==1, f"nonunique definition of {var}")
        rhs,bb=defs[var][0]
        m=re.fullmatch(pattern,rhs)
        require(m, f"unsupported definition of {var}: {rhs}")
        traced.add((bb,var))
        trace.append(f"{bb} {var} = {rhs}")
        return m.groups()
    def sites(prefix,count):
        found=[k for k,entries in defs.items() if any(rhs.startswith(prefix) for rhs,_ in entries)]
        require(len(found)==count, f"expected {count} sites of {prefix}")
        return found
    def field(var):
        borrow,=follow(var,DEREF+VALUE+r"\)")
        event,index=follow(borrow,r"&\(\(\*"+LOCAL+r"\)\.([01]): std::string::String\)")
        return event,int(index)
    maps=sites("BTreeMap::<&str, Vec<&str>>::new()",2)
    writers=[]
    for site in sites("Vec::<&str>::push(",2):
        vec,val=follow(site,r"Vec::<&str>::push\("+VALUE+", "+VALUE+r"\)")
        entry,=follow(vec,r"std::collections::btree_map::Entry::<'_, &str, Vec<&str>>::or_default\("+VALUE+r"\)")
        borrow,key=follow(entry,MAP+r"::entry\("+VALUE+", "+VALUE+r"\)")
        owner,=follow(borrow,"&mut "+LOCAL)
        require(owner in maps,"unknown write map")
        event,key_index=field(key)
        pe,payload_index=field(val)
        require(pe==event,"mixed events")
        option,=follow(event,r"copy \(\("+LOCAL+r" as Some\)\.0: &stream_monitor::StreamEvent\)")
        ref,=follow(option,r"<std::slice::Iter<'_, StreamEvent> as Iterator>::next\("+VALUE+r"\)")
        it,=follow(ref,"&mut "+LOCAL)
        new,=follow(it,"move "+LOCAL)
        arg,=follow(new,r"<&\[StreamEvent\] as IntoIterator>::into_iter\("+VALUE+r"\)")
        require(arg in ("_1","_2"),"unknown event slice")
        writers.append(dict(input=int(arg[1:]),key=key_index,payload=payload_index,map=owner))
    require(len({w["map"] for w in writers})==2,"shared writer map unsupported")

    report,=sites("check_sink_content(",1)
    sink,left,right,flag,output=follow(report,r"check_sink_content\("+", ".join([VALUE]*5)+r"\)")
    option,=follow(sink,r"copy \(\("+LOCAL+r" as Some\)\.0: &str\)")
    ref,=follow(option,r"<std::collections::btree_set::IntoIter<&str> as Iterator>::next\("+VALUE+r"\)")
    it,=follow(ref,"&mut "+LOCAL)
    new,=follow(it,"move "+LOCAL)
    moved,=follow(new,r"<BTreeSet<&str> as IntoIterator>::into_iter\("+VALUE+r"\)")
    union,=follow(moved,"move "+LOCAL)
    first,=follow(union,r"<Copied<"+KEYS+r"> as Iterator>::collect::<BTreeSet<&str>>\("+VALUE+r"\)")
    extend,=sites("<BTreeSet<&str> as Extend<&str>>::extend",1)
    borrow,second=follow(extend,r"<BTreeSet<&str> as Extend<&str>>::extend::<Copied<"+KEYS+r">>\("+VALUE+", "+VALUE+r"\)")
    follow(borrow,"&mut "+union)
    key_maps=[]
    for iterator in [first,second]:
        keys,=follow(iterator,r"<"+KEYS+r" as Iterator>::copied::<'_, &str>\("+VALUE+r"\)")
        ref,=follow(keys,MAP+r"::keys\("+VALUE+r"\)")
        owner,=follow(ref,"&"+LOCAL)
        require(owner in maps,"unknown keys map")
        key_maps.append(owner)
    reads=[]
    for text in [left,right]:
        ref,=follow(text,DEREF+VALUE+r"\)")
        value,=follow(ref,"&"+LOCAL)
        tag,lookup,default,repeated=follow(value,r"std::option::Option::<&Vec<&str>>::map_or::<String, "+CLOSURE+r">\("+VALUE+", "+VALUE+", const ZeroSized: "+CLOSURE+r"\)")
        follow(default,r"String::new\(\)")
        require(tag==repeated,"ambiguous closure")
        matching=[c for c in closures(mir) if "_1: "+tag+"," in c.splitlines()[0]]
        require(len(matching)==1,"missing bound closure")
        cb=blocks(matching[0])
        require(set(cb)=={"bb0","bb1","bb2"} and cb["bb2"].strip()=="return;","unsupported closure flow")
        deref=re.fullmatch(LOCAL+r" = <Vec<&str> as Deref>::deref\(copy _2\) -> \[return: bb1, unwind continue\];", cb["bb0"].strip())
        require(deref and cb["bb1"].strip()==f"_0 = slice::<impl [&str]>::concat::<str>(copy {deref[1]}) -> [return: bb2, unwind continue];","unsupported closure computation")
        owner_ref,lookup_key=follow(lookup,MAP+r"::get::<str>\("+VALUE+", "+VALUE+r"\)")
        owner,=follow(owner_ref,"&"+LOCAL)
        require(owner in maps and lookup_key==sink,"unbound lookup")
        reads.append(dict(map=owner,missing="",present="concat",closure=tag))
    contract,key=follow(flag,r"BTreeSet::<String>::contains::<str>\("+VALUE+", "+VALUE+r"\)")
    require(key==sink,"different contract key")
    follow(contract,r"&\(\(\*_3\)\.1: std::collections::BTreeSet<std::string::String>\)")
    findings,=follow(output,"&mut "+LOCAL)
    follow(findings,r"Vec::<StreamDivergence>::new\(\)")
    follow("_0","move "+findings)
    require(flow(body)==flow(control),"unsupported normal control-flow graph")
    def remainder(text):
        result={}
        for bb,contents in blocks(text).items():
            lines=[]
            for line in contents.splitlines():
                match=re.match(r"\s*(_\d+) = ",line)
                lines.append("<traced>" if match and (bb,match[1]) in traced else line.strip())
            result[bb]=lines
        return result
    require(remainder(body)==remainder(control),"changed untraced instructions")
    return dict(writers=writers,keys=key_maps,reads=reads,trace=trace)
