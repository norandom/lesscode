from pathlib import Path
import shutil
import sys
here=Path(sys.argv[1])
p=Path("native/src/step")
def add(file,key,after):
    file=p/(file+".rs")
    s=file.read_text()
    assert s.count(key)==1, key
    file.write_text(s.replace(key,key+after))
add("attempt","mod manifest;",'''
#[path="publication.rs"]
pub(super) mod trial;''')
add("attempt","let expected: Expected = serde_json::from_slice(&bytes).map_err(|e| e.to_string())?;",'''
        if trial::active(c) && matches!(expected.status,Status::Incomplete{..}) {
            return trial::partial(expected);
        }''')
add("plan","pub fn run_plan(mut args: PlanArgs) -> Result<u8, String> {",'''
    if let Some(path)=&args.declaration {
        let c=super::context::Context::open(&args.repo,path)?;
        if super::attempt::trial::active(&c) {
            return super::attempt::trial::plan(&c,&args);
        }
    }''')
add("check","let (context, attempt) = Attempt::prepare(&args)?;",'''
    if super::attempt::trial::active(&context) {
        return super::attempt::trial::check(&context,attempt.ok_or("review")?,&args);
    }''')
add("evidence","        let out = &c.declaration.outputs;\n        let v = self.verdict(c, &read(&out.verdict)?)?;",'')
f=p/'evidence.rs'
f.write_text(f.read_text().replace('        let v = self.verdict(c, &read(&out.verdict)?)?;', '''        if super::trial::active(c) {
            return super::trial::validate(c,self,read);
        }
        let v = self.verdict(c, &read(&out.verdict)?)?;'''))
shutil.copy(here/'publication.rs',p)
