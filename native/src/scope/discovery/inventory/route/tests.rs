use super::*;
fn check(l: &str, test: &str, src: &str, files: &[(&str, &str)]) -> R<Route> {
    let f = super::super::committed(
        &files
            .iter()
            .map(|(k, v)| (k.to_string(), v.as_bytes().to_vec()))
            .collect(),
    )?;
    derive(
        &f,
        l,
        test,
        if l == "python" && files[0].1.starts_with("import") {
            2
        } else {
            1
        },
        src,
        "run",
    )
}
#[test]
fn nested() {
    let mut files=[("tests/a/T.java","package a; class T { void t(){ A a = new A<>(); a.run(); } }"),
      ("main/a/A.java","package a; class A implements I { void run(){ other(); } void other(){} Object b = new B(){void other(){}}; }"),
      ("main/a/I.java","package a; interface I {}")];
    for _ in 0..2 {
        let r = check("java", "tests/a/T.java", "main/a/A.java", &files).unwrap();
        assert_eq!(r.helpers.iter().filter(|x| x.3 == "other").count(), 1);
        assert!(r.candidates.iter().any(|x| x.2 == "<anonymous>"));
        files.reverse();
    }
}
#[test]
fn modules() {
    let mut files=vec![("t.ts","import * as p from './mod'; describe('',function(){ var v:any=null;beforeEach(function(){v=new p.A();});it('',function(){v.run();});});"),
    ("mod.ts","export {default as A} from './A';"),("A.ts","export default class A{private data: List<T>; run(){this.data.foo();}} class List<T>{foo(){}}"),
    ("tsconfig.json",r#"{"compilerOptions":{"module":"commonjs"}}"#),("package.json","{}")];
    let r = check("typescript", "t.ts", "A.ts", &files).unwrap();
    assert!(r.ids.contains("data") && r.helpers.iter().any(|h| h.2 == "List" && h.3 == "foo"));
    files.push(("A.js", "export default class B {}"));
    assert!(check("typescript", "t.ts", "A.ts", &files).is_err());
}
#[test]
fn pkg() {
    let r = check(
        "python",
        "t.py",
        "pkg/a.py",
        &[
            ("t.py", "def test(): v = alias.A(y); v.run()"),
            ("pkg/__init__.py", "from .a import *"),
            ("pkg/a.py", "__all__=['A']\nclass A:\n def run(self): pass"),
        ],
    );
    assert!(r.unwrap_err().contains("package"));
    check(
        "python",
        "t.py",
        "pkg/a.py",
        &[
            (
                "t.py",
                "import pkg as alias\ndef test(): v = alias.A(y); v.run()",
            ),
            ("pkg/__init__.py", "from .a import *"),
            ("pkg/a.py", "__all__=['A']\nclass A:\n def run(self): pass"),
        ],
    )
    .unwrap();
}
#[test]
fn inherent() {
    let r=check("rust","t.rs","src/m.rs",&[("Cargo.toml","[package]\nname='pkg'\n[features]\ndefault=['std']\n[lib]\npath='src/lib.rs'\n[[test]]\npath='t.rs'"),
   ("t.rs","use pkg::A; fn t(){let mut v=A::<4>::new(); v.run(y).unwrap();}"),
   ("src/lib.rs","mod m; pub use crate::m::A;"),
   ("src/m.rs","pub struct A; impl<const C:usize> A<C>{fn run(){}} impl T for A{fn run(){}}")]).unwrap();
    assert_eq!(r.candidates.len(), 2);
}
#[test]
fn esm() {
    check(
        "javascript",
        "t.js",
        "a.js",
        &[
            (
                "t.js",
                "import A from './a.js';t(()=>{ const v = new A(); v.run(); });",
            ),
            ("package.json", r#"{"type":"module"}"#),
            ("a.js", "export default class A{run(){}}"),
        ],
    )
    .unwrap();
}

#[test]
fn rejects_indirect_or_changed_receivers() {
    for ctor in [
        "flag ? new A() : new B()",
        "A()",
        "new B()",
        "new A(); v = new B()",
    ] {
        let test = format!("import A from './a.js';t(()=>{{ let v = {ctor}; v.run(); }});");
        let files = [
            ("t.js", test.as_str()),
            ("package.json", r#"{"type":"module"}"#),
            ("a.js", "export default class A{run(){}}"),
        ];
        assert!(
            check("javascript", "t.js", "a.js", &files).is_err(),
            "{ctor}"
        );
    }
}

#[test]
fn incomplete_rust_build_is_refused() {
    for manifest in ["", "[package]", "[package]\nname='pkg'\n[features]\ndefault=['std']\n[lib]\npath='src/lib.rs'\n[[test]]\nname='unlocated'"] {
        let files = [
            ("t.rs","use pkg::A; fn t(){let mut v=A::new(); v.run(y);}"),
            ("Cargo.toml",manifest),
        ];
        assert!(check("rust","t.rs","src/m.rs",&files).is_err());
    }
}

#[test]
fn refuses_unsupported_typescript_resolution() {
    let source="import * as p from './m'; describe('',function(){ beforeEach(function(){v=new p.A();});it('',function(){v.run();});});";
    let files = [
        ("t.ts", source),
        ("m.ts", "export {default as A} from './A';"),
        ("A.ts", "export default class A{run(){}}"),
        (
            "tsconfig.json",
            r#"{"compilerOptions":{"module":"commonjs","baseUrl":"."}}"#,
        ),
        ("package.json", "{}"),
    ];
    assert!(check("typescript", "t.ts", "A.ts", &files).is_err());
}

#[test]
fn overloads_cannot_select_an_arbitrary_declaration() {
    let files = [
        (
            "tests/a/T.java",
            "package a; class T { void t(){ A a = new A(); a.run(); } }",
        ),
        (
            "main/a/A.java",
            "package a; class A { void run(){} void run(int x){} }",
        ),
    ];
    assert!(check("java", "tests/a/T.java", "main/a/A.java", &files)
        .unwrap_err()
        .contains("2 candidates"));
}

#[test]
fn distinguishes_literal_and_computed_entries() {
    for (title, want) in [("'runs'", Some("runs")), ("getTitle()", None)] {
        let test =
            format!("import A from './a.js';test({title}, t=>{{ const v = new A(); v.run(); }});");
        let files = [
            ("t.js", test.as_str()),
            ("a.js", "export default class A{run(){}}"),
            ("package.json", r#"{"type":"module"}"#),
        ];
        let r = check("javascript", "t.js", "a.js", &files).unwrap();
        assert_eq!(r.entry.as_deref(), want);
    }
}

#[test]
fn binds_hook_receiver_to_inner_test_title() {
    let files=[
        ("t.ts","import * as p from './m'; describe('suite',function(){ beforeEach(function(){v=new p.A();});it('case',function(){v.run();});});"),
        ("m.ts","export {default as A} from './A';"),
        ("A.ts","export default class A{run(){}}"),
        ("tsconfig.json",r#"{"compilerOptions":{"module":"commonjs"}}"#),
        ("package.json","{}"),
    ];
    let r = check("typescript", "t.ts", "A.ts", &files).unwrap();
    assert_eq!(r.entry.as_deref(), Some("case"));
}

#[test]
fn declared_test_package_is_only_an_external_edge() {
    let mut files=[
        ("t.js","import test from 'runner';import A from './a.js';test('works',t=>{const v=new A();v.run();});"),
        ("a.js","export default class A{run(){}}"),
        ("package.json",r#"{"type":"module"}"#)
    ];
    assert!(check("javascript", "t.js", "a.js", &files).is_err());
    files[2].1 = r#"{"type":"module","devDependencies":{"runner":"1"}}"#;
    let r = check("javascript", "t.js", "a.js", &files).unwrap();
    assert_eq!(r.external, Set::from(["runner".into()]));
    assert_eq!(r.sources, Set::from(["a.js".into()]));
}
