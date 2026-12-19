use std::{fs,process::Command};

#[test]
fn concrete_review_does_not_inherit_legacy_override(){
 for lang in ["js","py"]{
    let dir=std::env::temp_dir().join(format!("review-{}-{lang}",std::process::id()));
    fs::create_dir(&dir).unwrap();
    let bundle=std::path::Path::new(env!("CARGO_MANIFEST_DIR")).join(format!("tests/fixtures/{lang}.bundle"));
    let run=|exe:&str,args:&[&str],status:i32| {
        let out=Command::new(exe).current_dir(&dir).args(args).output().unwrap();
        let log=format!("{}{}",String::from_utf8_lossy(&out.stdout),String::from_utf8_lossy(&out.stderr));
        assert_eq!(out.status.code(),Some(status),"{log}");
        log
    };
    let git=|args:&[&str]|run("git",args,0);
    git(&["init","-b","main"]);
    git(&["fetch",bundle.to_str().unwrap(),"main"]);
    git(&["update-ref","refs/heads/main","FETCH_HEAD"]);
    git(&["read-tree","-u","--reset","HEAD"]);
    let cli=env!("CARGO_BIN_EXE_lesscode-core");
    let reason="concrete review requires complete observation";
    let log=run(cli,&["step","record","--declaration",".kiro/specs/fixture/step.json","--override","--reason","trial"],1);
    assert!(log.contains(reason),"{log}");
    let ledger=dir.join("ledger");
    assert!(!ledger.exists());
    let fake=r#"{"previous":"","date":"2026-12-19","result":"overridden","reason":"trial"}"#;
    fs::write(&ledger,fake).unwrap();
    git(&["add","-f","ledger"]);
    git(&["-c","user.name=trial","-c","user.email=trial@localhost","commit","-qm","trial"]);
    let log=run(cli,&["step","guard","--branch","main","--revision","HEAD"],1);
    assert!(log.contains(reason),"{log}");
    assert_eq!(fs::read_to_string(&ledger).unwrap(),fake);
    assert!(!dir.join(".git/lesscode/attempts").exists());
    fs::remove_dir_all(dir).unwrap();
 }
}
