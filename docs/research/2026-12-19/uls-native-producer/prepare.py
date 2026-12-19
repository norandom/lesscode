"""Instrument the disposable Rust command. No source checkout edits."""
import json
from pathlib import Path
from hashlib import sha256

driver=Path('native/src/adapters/driver/run_command.rs')
s=driver.read_text()
a='    let (batch, review, mutants_not_selected) = execute(&config, &args, jobs)?;'
b='    let incomplete = counts_by_class.contains_key(ERROR);'
assert s.count(a)==s.count(b)==1
s=s.replace(a,'''    let selection = selected::before(&config, &args)?;
    let (batch, mut review, mutants_not_selected) = execute(&config, &args, jobs)?;
    let evidence = selected::collect(&config, &selection, &batch, review.as_ref().unwrap());
    let partial = evidence["gap"].is_string();
    review.as_mut().unwrap()["worker"] = evidence;''').replace(b,b.replace('= counts','= partial || counts'))
driver.write_text(s+'\n#[path = "selected.rs"] mod selected;\n')
probe=Path('upstream.py').read_text()
probe=probe.replace("'namesake.' + lang","('more_itertools/namesake.py' if py else 'namesake.js')")
probe=probe.replace('start = time.time()', '''env.setdefault("ALTERNATE","0")
if os.getenv("PROTECTED")=="1":
    args=[a.replace("::SeekableTest::","::").replace("--match=.enqueue()","--match=undefined occupancy") for a in args]
start = time.time()''')
probe=probe.replace('sys.stdout.buffer.write(p.stdout)', '''if os.getenv("DROP")=="1" and p.returncode==0:
    path=Path(env["EVENTS"])
    rows=path.read_text().splitlines(True)
    rows.pop(next(i for i,s in enumerate(rows) if json.loads(s)["kind"]=="state"))
    path.write_text("".join(rows))
sys.stdout.buffer.write(p.stdout)''')
Path('probe.py').write_text(probe)
# Derive expected effects from prior independent clean tests, without importing attempts.
contract={}
for lang in ['py','js']:
    orig=json.loads(Path('ordinary.json').read_text())[lang+'-base']['record']
    prot=json.loads(Path(lang+'-chain.json').read_text())['runs']['reference']
    groups=orig['calls']
    contract[lang]=[
        dict(test=orig['loaded'][1],callers=[c for c,_ in groups],
             states=[s[-1] for _,seq in groups for s in seq]),
        dict(test=prot['test'],callers=[prot['caller']],states=prot['states'])]
contract['tools']={name:sha256(Path(name).read_bytes()).hexdigest() for name in
                   ['probe.py','capture_worker.py','watch.cjs','bin/node','images.txt']}
Path('oracle.json').write_text(json.dumps(contract,indent=2))
