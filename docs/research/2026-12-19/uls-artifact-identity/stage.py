"""Apply once to the archived cycle three delta, formatted before measurement."""
from pathlib import Path
import json,hashlib
def replace(s,x,y):
    assert s.count(x)==1,x
    return s.replace(x,y)
files=sorted(Path('verify').glob('new-*/raw/*/receipt.json'))
assert len(files)==26
vectors=[[p.read_bytes().decode(),hashlib.sha256(p.read_bytes()).hexdigest()] for p in files]
Path('native/tests/fixtures/vectors.json').write_text(json.dumps(vectors))
p=Path('native/src/adapters/observe.rs')
s=replace(p.read_text(),'    receipt_sha256: String,','    receipt_sha256: String,\n    artifact:String,')
s=replace(s,'let receipt = parse(&read(file)?)?;','let artifact=read(file)?;\nlet receipt_sha256=identity(&artifact);\nlet receipt=parse(&artifact)?;')
s=replace(s,'receipt_sha256: digest(receipt.to_string().as_bytes()),','receipt_sha256,artifact,')
p.write_text(s+'''
pub(crate) fn identity(raw:&str)->String{digest(raw.as_bytes())}
#[test]
fn previous_artifacts_keep_their_bytes(){
    let cases:Vec<(String,String)>=serde_json::from_str(include_str!("../../tests/fixtures/vectors.json")).unwrap();
    assert_eq!(cases.len(),26);
    for (raw,expected) in cases {
        assert_eq!(identity(&raw),expected);
        assert_ne!(identity(&(raw.clone()+" ")),expected);
        assert_eq!(parse(&raw).unwrap(),parse(&(raw+" ")).unwrap());
    }
}
''')
p=Path('native/src/step/publication.rs')
s=p.read_text().replace('H-ULS-354','H-ULS-355')
a=s.index('    let upstream = if history')
b=s.index('    let partial =',a)
body=s[a:b].replace('shared(&p,','shared(p,')
s=s[:a]+'''    let (original,candidate,obs,compact)=observe_arms(c,id,&history,&p)?;
    let failed=candidate.different();
'''+s[b:]
p.write_text(s+'''
fn observe_arms(c:&Context,id:&str,history:&V,p:&V)->R<(Arm,Arm,V,V)>{
'''+body.replace('    let failed = candidate.different();','')+'''
    Ok((original,candidate,obs,compact))
}
''')
p=Path('native/src/step/observation_receipt.rs')
s=replace(p.read_text(),'"references":refs','"references":refs,"mutation":mutation(&obs[side],s,side)?')
p.write_text(s+'''
fn mutation(arm:&V,selection:&V,side:&str)->R<V>{
    let raw=arm["artifact"].as_str().ok_or("missing artifact")?;
    let hash=observe::identity(raw);
    need(arm["receipt_sha256"]==hash,"mutation bytes changed")?;
    let value=parse(raw.as_bytes())?;
    need(value["review"]["snapshot"]==selection["snapshot"] &&
        value["review"]["planned"][0]["number"]==1,"wrong mutation plan")?;
    Ok(json!({"path":format!("/{side}/artifact"),"sha256":hash}))
}
''')
for lang in ['py','js']:
    p=Path('new-'+lang)/'readers.py'
    s=replace(p.read_text(),"    row,commit=publish('final')",'''    for rebind,msg in [(False,'mutation bytes changed'),(True,'unselected bytes')]:
        bad=read(e)
        arm=bad['observations']['step']
        arm['artifact']+=' '
        if rebind:
            h=sha256(arm['artifact'].encode()).hexdigest()
            arm['receipt_sha256']=h
            bad['invocation']['sides']['step']['mutation']['sha256']=h
        put(e,bad)
        rebound()
        reject('artifact-rebound' if rebind else 'artifact',msg,(result/'first.ledger').read_bytes())
        restore('final')
    row,commit=publish('final')''')
    p.write_text(s)
