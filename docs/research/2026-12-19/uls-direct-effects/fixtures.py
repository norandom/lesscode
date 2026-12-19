"""Reviewed project commands and observable window. Each test calls the provider exactly once."""
import json

PY_DEF = '''def ping(state, log):
    log('load ' + __file__)
    log('guard ' + str(int(not state[0])))
    if not state[0]:
        prior = state[0]
        WRITE
        raise ValueError('denied')
'''
PY_TEST = '''import PROVIDER as helper
import os
def test_call():
    stream = open(os.environ['LOG'], 'w')
    try:
        def log(row):
            print(row, file=stream)
        log('entry ' + __file__ + ' ' + os.environ['PYTEST_XDIST_WORKER'])
        state = [0]
        alias = state
        log('input account')
        log('before ' + str(state[0]))
        try:
            helper.ping(state, log)
        except ValueError as e:
            log('error ' + str(e))
        log('read ' + str(alias[0]))
        log('exit normal')
    finally:
        stream.close()
'''

JS_DEF = '''export function ping(stateTYPE) {
 console.log("load", import.meta.url)
 console.log("guard", Number(!state.attempts))
 if (!state.attempts) {
  const prior = state.attempts
  WRITE
  throw new Error("denied")
 }
}
'''
JS_TEST = '''import * as helper from "./PROVIDER.EXT";
async function test_call() {
 console.log("entry",import.meta.url)
 const state = {attempts:0, absentValue:undefined, value:null}
 const alias = state
 console.log("input account")
 console.log("before", state.attempts)
 console.log("tags", "missing" in state, "absentValue" in state, typeof state.absentValue, state.value)
 try {
  helper.ping(state)
 } catch (error) {
  console.log("error", error.message)
 }
 await Promise.resolve()
 console.log("read", alias.attempts)
 console.log("exit normal")
}
await test_call()
'''
JAVA_DEF = '''public final class NAME {
 public static void ping(){
  System.out.println("load " + NAME.class.getResource("NAME.class"));
  System.out.println("guard " + (State.a[0]==0 ? 1 : 0));
  if (State.a[0]==0) {
   int prior = State.a[0];
   WRITE
   throw new IllegalStateException("denied");
  }
 }
}
'''
JAVA_TEST = '''class State { static final int[] a = {0}; }
public class UseTest {
 public static void main(String[] args) {
  System.out.println("entry " + UseTest.class.getResource("UseTest.class"));
  int[] alias = State.a;
  System.out.println("input account");
  System.out.println("before " + State.a[0]);
  try { PROVIDER.ping(); } catch (IllegalStateException e) {
   System.out.println("error " + e.getMessage());
  }
  System.out.println("read " + alias[0]);
  System.out.println("exit normal");
 }
}
'''
RS_DEF = r'''pub fn ping(state: &mut u8) -> Result<(), &'static str> {
 struct Marker;
 crate::log(String::from("load ") + std::any::type_name::<Marker>());
 crate::log(String::from("guard ") + &u8::from(*state==0).to_string());
 if *state==0 {
  let prior = *state;
  WRITE
  return Err("denied");
 }
 Ok(())
}
'''
RS_TEST = r'''mod PROVIDER;
fn log(line:String){
 let mut f=std::fs::OpenOptions::new().append(true).create(true).open(std::env::var("LOG").unwrap()).unwrap();
 std::io::Write::write_all(&mut f,(line+"\n").as_bytes()).unwrap();
}
#[test]
fn test_call(){
 log(String::from("entry ")+std::env::current_exe().unwrap().to_str().unwrap());
 let mut state = 0u8;
 log(String::from("input account"));
 log(String::from("before ")+&state.to_string());
 let outcome=PROVIDER::ping(&mut state);
 log(String::from("error ")+outcome.unwrap_err());
 let alias = &state;
 log(String::from("read ")+&alias.to_string());
 log(String::from("exit normal"));
}
'''

def project(language,arm):
    rust=language=='rust'
    java=language=='java'
    chosen='early' if arm=='alternate' else 'late'
    if java:
        chosen=chosen.title()
    files={}
    if language=='python':
        test,caller,body='test_use.py',PY_TEST,PY_DEF
        write="state[0] = N; log('write ' + str(prior) + ' ' + str(state[0]))"
        suffix='py'
    elif language in ['typescript','javascript']:
        ts=language=='typescript'
        suffix='ts' if ts else 'js'
        test,caller='use.test.'+suffix,JS_TEST.replace('EXT',suffix)
        body=JS_DEF.replace('TYPE',': {attempts:number}' if ts else '')
        files['package.json']='{"type":"module"}'
        if ts:
            files['tsconfig.json']=json.dumps({'compilerOptions':dict(moduleResolution='bundler',module='esnext',target='es2022',allowImportingTsExtensions=True,noEmit=True)})
        write='state.attempts = N; console.log("write",prior,state.attempts)'
    elif java:
        suffix='java'
        test,caller,body='UseTest.java',JAVA_TEST,JAVA_DEF
        write='State.a[0] = N; System.out.println("write "+prior+" "+State.a[0]);'
    else:
        suffix='rs'
        test,caller,body='src/lib.rs',RS_TEST,RS_DEF
        files['Cargo.toml']='[package]\nname="sample"\nversion="1.0.0"'
        write='*state=N; crate::log(String::from("write ")+&prior.to_string()+" "+&state.to_string());'
    files[test]=caller.replace('PROVIDER',chosen)
    paths=[]
    for name in (['Early','Late'] if java else ['early','late']):
        path=('src/' if rust else '')+name+'.'+suffix
        paths.append(path)
        edit='' if name.lower()=='early' or arm=='omit' else write.replace('N','(0 + 1)' if arm=='equal' else '1')
        files[path]=body.replace('NAME',name).replace('WRITE',edit)
    return files,test,paths,int(arm!='alternate')
