set -eu
cd "$W"
sha256sum --quiet -c "$K/live.sha256"
cp -r kit resume
cp logs/js/history.bundle logs/js/initial.bundle
# Branch names for the disposable specimen only. Keep both revisions.
python3 - <<'PY'
from pathlib import Path
p=Path('resume/crossing.py')
s=p.read_text().replace("git('switch','-qc',case)", """git('branch','-m','main','saved')
        git('switch','-qc','main')""")
s=s.replace("commit(case,str(path))","""candidate=commit(case,str(path))
        assert git('rev-parse','main')==candidate""")
s=s.replace("rc=check(case)", """key='launcher' if case=='altered' else case
        rc=check(key)
        selected=read(d/(key+'.expected.json'))
        assert selected['candidate']==candidate or (case=='changed-plan' and rc==3)
        git('branch','-m',case+'-control')
        git('branch','-m','saved','main')""")
p.write_text(s)
p=Path('resume/live.py')
s=p.read_text()
a=s.index('    op=setup()')
b=s.index("    if l=='js':",a)
p.write_text(s[:a]+"""    op=read(d/'declaration')['observation_v1']['worker']['op']
    assert read(d/'altered.expected.json')['candidate']==git('rev-parse','main')!=git('rev-parse','altered')
    assert read(d/'fault.verdict.json')['result']=='refused'
"""+s[b:])
PY
sha256sum resume/{crossing,live}.py
