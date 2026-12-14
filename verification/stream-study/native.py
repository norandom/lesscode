"""Reproduce the fixed stream and byte-order studies on native hosted machines."""
import ast
import gzip
import hashlib
import itertools
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
ROOT = Path(os.environ["RUNNER_TEMP"]) / "stream-study"
ROOT.mkdir(exist_ok=True)
OUT = ROOT / "evidence"
OUT.mkdir(exist_ok=True)
WIN = os.name == "nt"
EXT = ".exe" if WIN else ""
Z3 = ROOT / "solver" / "bin" / ("z3" + EXT)
PAYLOADS = ("", "a", "aa", "a\n", "é")


def run(args, cwd=ROOT, **kwargs):
    return subprocess.run(list(map(str, args)), cwd=cwd, check=True, **kwargs)


def output(args, cwd=ROOT):
    return run(args, cwd, stdout=subprocess.PIPE).stdout.decode("utf-8").strip()


def save(name, value):
    (OUT/name).write_text(json.dumps(value, indent=2), encoding="utf-8")


def fetch(url, path, digest):
    run(["curl", "--fail", "--location", "--silent", "--show-error", "--retry", "3", url, "-o", path])
    assert hashlib.sha256(path.read_bytes()).hexdigest() == digest


def setup():
    target, digest = (("x64-win", "de12fb2160798a464244954236b28da597e79289f33955b170853b8bf0d1f078") if WIN else
                      ("x64-osx-10.15.7", "a1f6ef3c99456147c4d3f2652dc6bc90951c4ab3fe7741a255eb794f0ab8938c"))
    if platform.machine().lower() not in ("amd64", "x86_64"):
        raise ValueError("the frozen Z3 distribution needs native x86-64")
    archive = ROOT/"solver.zip"
    fetch(f"https://github.com/Z3Prover/z3/releases/download/z3-4.8.12/z3-4.8.12-{target}.zip", archive, digest)
    with zipfile.ZipFile(archive) as z:
        z.extractall(ROOT)
    (ROOT/f"z3-4.8.12-{target}").rename(ROOT/"solver")
    Z3.chmod(0o755)
    save("host.json", dict(platform=platform.platform(), machine=platform.machine(),
                           solver=output([Z3,"--version"]), clang=output(["clang","--version"]),
                           rust=output(["rustc","-Vv"]), revision=os.environ["GITHUB_SHA"]))


def crate(path, main):
    (path/"src").mkdir(parents=True)
    shutil.copy(HERE/"stream.toml",path/"Cargo.toml")
    shutil.copy(HERE/"stream.lock",path/"Cargo.lock")
    shutil.copy(HERE/main,path/"src/main.rs")


def cstudy():
    base = ROOT/"c"
    base.mkdir()
    tar = base/"zlib.tgz"
    fetch("https://codeload.github.com/madler/zlib/tar.gz/51b7f2abdade71cd9bb0e7a373ef2610ec6f9daf",tar,
          "d9e270d46252734aa49770fbc544125391617956266f220bd63216c834f3a522")
    run(["cmake","-E","tar","xzf",tar],base)
    next(base.glob("zlib-*")).rename(base/"baseline")
    for name in ("candidate","adverse"):
        shutil.copytree(base/"baseline",base/name)
    run([sys.executable,HERE/"prepare.py"],base)
    drv = base/"extractor"
    crate(drv,"lower.rs")
    bits = 32 if WIN else 64
    lower = drv/"src/main.rs"
    if WIN:
        lower.write_text(lower.read_text().replace('Some("unsigned long") => Ok(64)','Some("unsigned long") => Ok(32)').replace("&& bits == 64","&& bits == 32"))
    run(["cargo","build","--locked"],drv)
    extractor = drv/"target/debug"/("lesscode-core"+EXT)
    cpp = (HERE/"dictionary.cc").read_text().replace("sizeof(unsigned long) == 8",f"sizeof(unsigned long) == {bits//8} && sizeof(void*) == 8")
    (base/"dictionary.cc").write_text(cpp)
    formulas = []
    statuses = {}
    objects = "adler32 compress crc32 deflate gzclose gzlib gzread gzwrite infback inffast inflate inftrees trees uncompr zutil".split()
    for name in ("baseline","candidate","adverse"):
        path = base/name
        flags = ["-O2","-I.","-D_CRT_SECURE_NO_WARNINGS"] if WIN else ["-O2","-I.","-DHAVE_UNISTD_H"]
        with (path/"ast.json").open("wb") as stream:
            run(["clang","-std=c11",*flags,"-fsyntax-only","-Xclang","-ast-dump=json","inflate.c"],path,stdout=stream)
        with (OUT/f"{name}.locations").open("wb") as locations:
            model = run([extractor,"ast.json","inflate.c","f_"+name],path,stdout=subprocess.PIPE,stderr=locations)
        formulas.append(model.stdout.decode())
        # Compile and link entirely with the runner's native Clang and system SDK.
        for unit in objects:
            run(["clang","-std=c11",*flags,"-c",unit+".c","-o",unit+".o"],path)
        obj = [name+".o" for name in objects]
        if WIN:
            # Use the C++ driver paired with the Visual Studio STL on this runner.
            run(["cl.exe","/nologo","/std:c++17","/EHsc","/O2","/I.",base/"dictionary.cc",*obj,"/Fe:dict.exe"],path)
        else:
            run(["clang++","-std=c++17",*flags,base/"dictionary.cc",*obj,"-o","dict"],path)
        run(["clang","-std=c11",*flags,"test/example.c",*obj,"-o","example"+EXT],path)
        with (OUT/f"{name}.example").open("wb") as f:
            statuses[name] = subprocess.run([str(path/("example"+EXT))],cwd=path,stdout=f,stderr=subprocess.STDOUT).returncode
    assert statuses["baseline"] == statuses["candidate"] == 0 and statuses["adverse"] != 0, statuses
    query = OUT/"byte-order.smt2"
    query.write_text("(set-logic QF_BV)\n(define-sort U () (_ BitVec "+str(bits)+"))\n"+"\n".join(formulas)+
                     "\n(declare-const x U)\n(push)\n(assert (distinct (f_baseline x) (f_candidate x)))\n(check-sat)\n(pop)\n"+
                     f"(assert (bvule x (_ bv4294967295 {bits})))\n(assert (distinct (f_baseline x) (f_adverse x)))\n(check-sat)\n(get-value (x))\n")
    answer = output([Z3,"-T:10",query])
    (OUT/"byte-order.out").write_text(answer)
    match = re.fullmatch(r"unsat\s+sat\s+\(\(x #x([0-9a-f]+)\)\)",answer)
    assert match,answer
    witness = match[1]
    ids = {n:output([base/n/("dict"+EXT),witness],base/n) for n in statuses}
    expected = int.from_bytes(int(witness,16).to_bytes(4,"little"),"big")
    assert int(ids["candidate"],16)==int(ids["baseline"],16)==expected and ids["adverse"]!=ids["baseline"]
    save("c-result.json",dict(bits=bits,witness=witness,ids=ids,examples=statuses))


def stream_crate(path):
    crate(path,"stream.rs")
    (path/"src/lib.rs").write_text("pub mod stream_monitor;\n")
    shutil.copy(REPO/"native/src/stream_monitor.rs",path/"src/stream_monitor.rs")
    (path/"tests").mkdir()
    shutil.copy(REPO/"native/tests/stream_monitor.rs",path/"tests/stream_monitor.rs")


def compile_stream(path,name):
    run(["cargo","nextest","run","--locked","--test","stream_monitor"],path)
    run(["cargo","build","--locked"],path)
    exe = path/(name+EXT)
    shutil.copy2(path/"target/debug"/("lesscode-core"+EXT),exe)
    return exe


def requests(words):
    return ("\n".join(json.dumps([[dict(sink="xyz"[v//5],payload=PAYLOADS[v%5],seq=i) for i,v in enumerate(side,1)]
                                 for side in w]) for w in words)+"\n").encode()


def streamstudy():
    path=ROOT/"streams"
    stream_crate(path)
    original=compile_stream(path,"baseline")
    with (path/"tests/stream_monitor.rs").open("ab") as f:
        f.write((HERE/"pin.rs").read_bytes())
    run([sys.executable,HERE/"refactor.py"],path)
    candidate=compile_stream(path,"candidate")
    src=path/"src/stream_monitor.rs"
    clean=src.read_text()
    old=".1.push_str(&event.payload)"
    assert clean.count(old)==1
    src.write_text(clean.replace(old,".1.insert_str(0, &event.payload)"))
    run(["cargo","build","--locked"],path)
    adverse=path/"target/debug"/("lesscode-core"+EXT)
    archive=json.loads(gzip.decompress((HERE/"archived-pairs.json.gz").read_bytes()))
    words={tuple(map(tuple,w)) for w in archive}
    histories=[h for n in range(4) for h in itertools.product(range(10,15),repeat=n)]
    words.update(itertools.product(histories,repeat=2))
    assert len(words)==26584
    batch=requests(sorted(words))
    data=[run([exe],path,input=batch,stdout=subprocess.PIPE).stdout.splitlines() for exe in (original,candidate,adverse)]
    assert all(len(lines)==len(words) for lines in data)
    assert data[0]==data[1]
    errors=sum(a!=b for a,b in zip(data[0],data[2]))
    digest=hashlib.sha256(b"\n".join(data[0])).hexdigest()
    assert errors==13903 and digest=="0db88b01a9ccbdead9c0883da4917ab7ac57a18537fffd525f2c3c872b94b0c6"
    save("stream-result.json",dict(cases=len(words),clean_differences=0,adverse_differences=errors,output_sha256=digest))


def searchstudy():
    path=ROOT/"search"
    stream_crate(path)
    src=path/"src/stream_monitor.rs"
    original=src.read_text()
    from observe import instrument
    tree=ast.parse((HERE/"sg23_trace.py").read_text())
    trace,=[ast.literal_eval(node.value) for node in tree.body if isinstance(node,ast.Assign) and
            any(isinstance(t,ast.Name) and t.id=="trace" for t in node.targets)]
    site="    for sink in all_sinks {"
    for name,source in (("clean-trace",original),("line-trace",instrument(original))):
        assert source.count(site)==1
        src.write_text(source.replace(site,trace+site))
        compile_stream(path,name)
    queue=path/"queue"
    (queue/"src").mkdir(parents=True)
    for origin,dest in (("queue.toml","Cargo.toml"),("queue.lock","Cargo.lock"),("queue.rs","src/main.rs")):
        shutil.copy(HERE/origin,queue/dest)
    run(["cargo","build","--locked"],queue)
    search=(HERE/"search.py").read_text().replace('"z3/usr/bin/z3"',repr(str(Z3)))
    if WIN:
        for exe in ("./clean-trace","./line-trace","queue/target/debug/sg20-hybrid"):
            search=search.replace('"'+exe+'"',repr(str(path/(exe+EXT))))
    (path/"search.py").write_text(search)
    results=path/"results"
    (results/"queries").mkdir(parents=True)
    run([sys.executable,"search.py"],path)
    rows=[json.loads(line) for line in (results/"streams.jsonl").read_text().splitlines()]
    digest=hashlib.sha256(json.dumps(rows,sort_keys=True,separators=(",",":")).encode()).hexdigest()
    reference=json.loads((HERE/"reference.json").read_text())
    assert len(rows)==2640 and len(list((results/"queries").glob("*.out")))==80
    save("search-result.json",dict(decisions=len(rows),solver_replays=80,native_sha256=digest,
                                   linux_sha256=reference["decisions"],identical=digest==reference["decisions"]))
    shutil.make_archive(str(OUT/"search"),"zip",results)
    # Seal the clean stream before building any held-out variant.
    from panel import EDITS
    words=sorted({tuple(map(tuple,r["word"])) for r in rows})
    batch=requests(words)
    outputs={}
    for name in ("clean","equivalent",*EDITS):
        source=original
        edits=EDITS.get(name, [("cand_lines.sort_unstable();","cand_lines.sort();")] if name=="equivalent" else [])
        for old,new in edits:
            assert source.count(old)==(2 if name=="empty_order_events" else 1)
            source=source.replace(old,new)
        src.write_text(source)
        exe=compile_stream(path,name)
        records=run([exe],path,input=batch,stdout=subprocess.PIPE).stdout.splitlines()
        assert len(records)==len(words)
        outputs[name]=dict(zip(words,records))
    assert outputs["clean"]==outputs["equivalent"]
    hits={}
    for r in rows:
        key=tuple(map(tuple,r["word"]))
        record=outputs["clean"][key]
        assert hashlib.sha256(record).hexdigest()==r["digest"]
        hits.setdefault((r["arm"],r["seed"]),set()).update(n for n in EDITS if outputs[n][key]!=record)
    totals={arm:sum(len(h) for (a,_),h in hits.items() if a==arm) for arm in ("control","line_set")}
    save("search-score.json",dict(held_out_totals=totals,distinct_pairs=len(words)))
    assert totals=={"control":56,"line_set":55}, totals
    assert digest==reference["decisions"],"native decision stream differs; raw stream retained"

if __name__=="__main__":
    {"setup":setup,"c":cstudy,"rust":streamstudy,"search":searchstudy}[sys.argv[1]]()
