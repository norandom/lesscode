from pathlib import Path
import os
p=Path(os.environ['W'])/'source/native/src/probe.rs'
s=p.read_text()
def replace(a,b):
    global s
    assert s.count(a)==1,a
    s=s.replace(a,b)
replace('    for n in nodes {','''    let local=binding(file,text,role,&nodes)?;
    let bound=local["name"].as_str().unwrap_or("");
    for n in nodes {''')
replace('let v=obj.text();','let v=bound;')
replace('''"_uls('load-call',f.tell()); "''','''&format!("_uls('load-call',{bound}.tell()); ")''')
replace('''"_uls('loads',__import__('sys')._getframe(1).f_locals['f'].tell(),repr(s)); "''',
        '''&format!("_uls('loads',__import__('sys')._getframe(1).f_locals['{bound}'].tell(),repr(s)); ")''')
replace(r'''"Witness.event(\"single \"+current+\" \"+position);"''',
        r'''&format!("Witness.event(\"single \"+{bound}+\" \"+this.position);")''')
replace('''"crate::witness(format!(\\"alphanumeric {} {}\\",data.len(),self.len()));"''',
        '''&format!("crate::witness(format!(\\"alphanumeric {{}} {{}}\\",{bound}.len(),self.len()));")''')
replace('{"edits":edits','{"binding":local,"edits":edits')
p.write_text(s+'\ninclude!("locals.rs");\n')
