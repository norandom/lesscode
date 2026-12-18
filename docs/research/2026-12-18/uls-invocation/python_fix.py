from pathlib import Path
import hashlib,shutil,re,json,os
w=Path(os.environ['W'])
def get(p):return json.loads(p.read_bytes())
initial=w/'logs/py-initial'
d=w/'logs/py'
def verify(p):
    data=get(p/'fault.step-run.json')['workers'][0]['collection']
    rule=get(p/'declaration')['observation_v1']['worker']
    assert len(data)==2 and get(p/'fault.expected.json')['status']=='incomplete'
    for i,c in enumerate(data):
        log=(p/f'fault.step-run.first-run-w1-{i+1}.log').read_text()
        assert c['plain']==c['actual'] and c['events']!=rule['events']
        assert "stderr.write('SITE_IN_0" in log
        block,=log.split('BEGIN='+c['id']+':'+str(c['pid'])+'\n')[1:]
        lines=block.splitlines()
        end=rule['events'][-1]
        hits=['ULS-'+get(p/'start.out')['entry']['marker'][4:] if e=='HIT='+c['id']+':'+str(c['pid']) else e
              for e in lines[:lines.index(end)+1]]
        assert hits==rule['events'],hits
if __name__=='__main__':
    verify(d)
    corrected=w/'corrected'
    shutil.copytree(w/'kit',corrected)
    path=corrected/'observe.py'
    s=path.read_text()
    i=s.index('    events=re.findall')
    j=s.index('    events=events[events.index',i)
    path.write_text(s[:i]+r'''    assert l=='py'
    block,=out.split('BEGIN='+tag+':'+str(pid)+'\n')[1:]
    events=block.splitlines()
    assert events[0]=='SITE_IN_0'
'''+s[j:])
    review=get(corrected/'review.json')
    rule=review['python']['doc']['observation_v1']['worker']
    support=['observe.py','runner.sh','trace.mjs','controls.py','measure.py','common.py']
    rule['adapter']=hashlib.sha256(b''.join((corrected/s).read_bytes() for s in support)).hexdigest()
    (corrected/'review.json').write_text(json.dumps(review,sort_keys=True)+'\n')
    p=corrected/'live.py'
    s=p.read_text()
    p.write_text(s[:s.index('    x=scan')]+"""    x=read(d/'start.out')
    op,test=pair(x)
"""+s[s.index('    for f in ['):])
    for folder in ['logs','sessions','jobs']:
        (w/folder/'py').rename(w/folder/'py-initial')
    d.mkdir()
    for name in ['raw','start','derive']:
        for ext in ['out','err']:shutil.copyfile(initial/(name+'.'+ext),d/(name+'.'+ext))
    rows=list(map(json.loads,(initial/'calls').read_text().splitlines()))
    assert rows[-1][0]=='fault' and len(rows)==4
    rows[-1][0]='initial-fault'
    (d/'calls').write_text(''.join(json.dumps(r)+'\n' for r in rows))
