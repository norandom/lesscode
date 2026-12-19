from pathlib import Path
import shutil
import json
root=Path('native/src/step')
shutil.copy(Path(__file__).with_name('review_anchor.rs'),root)
def edit(file,old,new):
    p=root/(file+'.rs')
    s=p.read_text()
    assert s.count(old)==1
    p.write_text(s.replace(old,new))
edit('mod','mod reviewed_check;', 'mod review_anchor;\nmod reviewed_check;')
edit('declaration','Self::from_base(&context.repo, &context.base_tree, &context.declaration)','''let result=Self::from_base(&context.repo, &context.base_tree, &context.declaration)?;
        super::review_anchor::verify(context,result.as_ref())?;
        Ok(result)''')
edit('committed','let mut required = selected(repo, tree, branch)?;', 'let mut required = crate::step::review_anchor::required() || selected(repo, tree, branch)?;')
budget=Path('native/complexity-budgets.json')
v=json.loads(budget.read_bytes())
v['files'].append(dict(path='step/review_anchor.rs',max_logical_units=300,
    owner='unified-language-support',allocation='Independent Git review authority',disposition=None))
budget.write_text(json.dumps(v,indent=1)+'\n')
