from pathlib import Path
import os
k,j,w=[Path(os.environ[key]) for key in ['K','J','W']]
path=w/'source/native/src/inventory.rs'
t=path.read_text()
def edit(old,new):
    global t
    assert t.count(old)==1,old
    t=t.replace(old,new)
i=t.index('    let hit=x["hits"]')
end=t.index('    let site=json!',i)
t=t[:i]+'''    let binding=binding(root,lang,name,&x,test,&text)?;
    let gap=|why:&str,site:Value|Ok(json!({"gap":why,"site":site,"binding":binding,"snapshot":x["snapshot"],"complete":false}));
    let chosen=&binding["selected"];
    if chosen.is_null(){return gap("no constructor match",json!([test]));}
    let line=chosen["site"][0].as_u64().unwrap() as usize;
    if chosen["basis"]!="constructor name"{return gap("receiver reassigned",json!([test,line]));}
'''+t[end:]
edit('    let (setup,owner)=match setup','''    if writes(lang,&text)?.iter().any(|(pos,id,_)|id==receiver && *pos>line && *pos<=i+1){
        return gap("receiver changed before read",json!([test,i+1]));
    }
    let (setup,owner)=match setup''')
edit('Some(m)=>simple(m.trim_end_matches("()")),','''Some(m)=>simple(m.trim_end_matches("()")) ||
            (lang=="java" && m.split_once('(').is_some_and(|(method,a)|simple(method) &&
                a.strip_prefix('"').and_then(|v|v.strip_suffix("\\")")).is_some_and(simple))),''')
edit("    for v in changes{", """    for v in changes{
        let cast;
        let v=if lang=="java" && arg.starts_with('('){
            cast=format!("{} {v}",arg.split_inclusive(')').next().unwrap());
            cast.as_str()
        }else{v};""")
edit('vec!["extern crate","fn amplified("]','vec!["extern crate std"," as std;","fn amplified("]')
edit('Ok(json!({"snapshot":x["snapshot"],"site":site,"receiver":receiver','Ok(json!({"binding":binding,"snapshot":x["snapshot"],"site":site,"receiver":receiver')
path.write_text(t+(k/'receiver.rs').read_text())
