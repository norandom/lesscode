use lesscode_core::scope::discovery::Inventory;
use std::{fs, path::PathBuf};
struct Fixture(PathBuf);
impl Fixture {
    fn new(name: &str) -> Self {
        let dir =
            std::env::temp_dir().join(format!("lesscode-discovery-{name}-{}", std::process::id()));
        fs::create_dir(&dir).unwrap();
        let tree = Self(dir);
        tree.write("src/pkg/api.py", "raise Exception('never execute')\n");
        tree.write("tests/check.py", "pass\n");
        tree.write("pyproject.toml", "[project]\n");
        tree
    }
    fn write(&self, path: &str, data: &str) {
        let file = self.0.join(path);
        fs::create_dir_all(file.parent().unwrap()).unwrap();
        fs::write(file, data).unwrap();
    }
    fn read(&self) -> Result<Inventory, lesscode_core::scope::ScopeError> {
        Inventory::read(
            &self.0,
            &["src".into()],
            &["tests".into()],
            &["pyproject.toml".into()],
        )
    }
}
impl Drop for Fixture {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.0).unwrap();
    }
}
#[test]
fn discovery_identity_binds_inputs_and_is_relocatable() {
    let a = Fixture::new("one");
    let b = Fixture::new("two");
    let id = a.read().unwrap().identity(None).unwrap();
    assert_eq!(b.read().unwrap().identity(Some(&id)).unwrap(), id);
    b.write("src/pkg/api.py", "pass");
    assert!(b.read().unwrap().identity(Some(&id)).is_err());
    a.write("pyproject.toml", "# new");
    assert!(a.read().unwrap().identity(Some(&id)).is_err());
    a.write("src/note.txt", "not Python");
    let scan = a.read().unwrap();
    assert_eq!(scan.excluded, ["src/note.txt"]);
    assert_eq!(scan.files["src/pkg/api.py"].module_path, "pkg/api.py");
}
#[test]
fn discovery_refuses_unsafe_or_ambiguous_populations() {
    let a = Fixture::new("invalid");
    for path in ["../src", "missing", "tests/nested", "tests", "src/../tests"] {
        assert!(Inventory::read(&a.0, &[path.into()], &["tests".into()], &[]).is_err());
    }
    a.write("src/pkg/api/__init__.py", "pass");
    assert!(a.read().err().unwrap().0.contains("ambiguous"));
}
#[cfg(unix)]
#[test]
fn discovery_refuses_links_in_roots_and_subtrees() {
    let a = Fixture::new("link");
    std::os::unix::fs::symlink(a.0.join("src"), a.0.join("tests/link")).unwrap();
    assert!(a.read().is_err());
    assert!(Inventory::read(&a.0, &["tests/link/pkg".into()], &[], &[]).is_err());
}
#[test]
fn discovery_refuses_truncation() {
    let a = Fixture::new("limit");
    for i in 0..98 {
        a.write(&format!("src/m{i}.py"), "pass");
    }
    assert_eq!(a.read().unwrap().files.len(), 100);
    a.write("src/extra.py", "pass");
    assert!(a.read().err().unwrap().0.contains("truncated"));
}

use lesscode_core::scope::discovery::index::Index;
#[test]
fn discovery_qualifies_owners_and_requires_a_unique_seed() {
    let a = Fixture::new("index");
    let path = "src/pkg/api.py";
    a.write(path,"class A:\n def load(self):\n  def nested():\n   work()\n  return nested()\nclass B:\n def load(self): return work()\nboot()\n");
    let idx = Index::build(&a.read().unwrap()).unwrap();
    assert!(idx
        .seed(path, "load", None)
        .unwrap_err()
        .0
        .contains("--line"));
    assert_eq!(idx.seed(path, "load", Some(7)).unwrap().owner, "B");
    assert!(idx.seed(path, "missing", None).is_err());
    assert_eq!(
        idx.calls
            .iter()
            .map(|c| c.owner.as_str())
            .collect::<Vec<_>>(),
        ["A.load.nested", "A.load", "B.load", "<module>"]
    );
    a.write("tests/check.py", "def bad(");
    assert!(Index::build(&a.read().unwrap()).is_err());
}

#[test]
fn discovery_joins_call_layers_without_assuming_method_dispatch() {
    let a = Fixture::new("edges");
    a.write(
        "src/pkg/api.py",
        "def helper(): pass\ndef read():\n helper()\n remote()\n",
    );
    a.write(
        "src/pkg/use.py",
        "from .api import read as load\ndef entry(): load()\n",
    );
    a.write(
        "tests/check.py",
        "from pkg.api import read\ndef test_read(): read()\nobj.read()\n",
    );
    a.write(
        "tests/direct.py",
        "from pkg.api import read\ndef test_direct(): read()\n",
    );
    let inv = a.read().unwrap();
    let idx = Index::build(&inv).unwrap();
    let view = inv.neighborhood(&idx, idx.seed("src/pkg/api.py", "read", None).unwrap());
    assert_eq!(view.incoming[0].call.spelling, "load");
    assert_eq!(view.outgoing[0].target.as_ref().unwrap().spelling, "helper");
    assert_eq!(view.outgoing[1].resolver, "unresolved");
    assert_eq!(view.direct_tests.len(), 1);
    assert_eq!(view.alternatives[0].call.spelling, "read");
    assert_eq!(view.alternatives[0].resolver, "unresolved");
    assert_eq!(view.alternatives[1].call.spelling, "obj.read");
}

fn links(caller: &str, init: &str) -> Vec<lesscode_core::scope::discovery::edges::Edge> {
    let a = Fixture::new("links");
    a.write("src/pkg/api.py", "def f(): pass\n");
    a.write("src/pkg/__init__.py", init);
    a.write("tests/check.py", caller);
    let inv = a.read().unwrap();
    let idx = Index::build(&inv).unwrap();
    let seed = idx.seed("src/pkg/api.py", "f", None).unwrap();
    let mut view = inv.neighborhood(&idx, seed);
    inv.explain(&idx, seed, &mut view);
    view.direct_tests
}

#[test]
fn discovery_import_witnesses_are_conservative() {
    let export = "from .api import f as f\n";
    let simple = "import pkg as p\ndef test(): p.f()\n";
    let cases = links(simple, export);
    assert_eq!(cases[0].resolver, "unresolved");
    assert_eq!(cases[0].evidence.len(), 2);
    assert_eq!(
        links("from pkg import api as p\ndef test(): p.f()\n", "").len(),
        1
    );
    assert_eq!(
        links(
            "import pkg as p\ndef test():\n from pkg.mod import Other\n p.session[0]=0\n p.f()\n",
            export
        )
        .len(),
        1
    );
    for bad in [
        "def test(p): p.f()",
        "p = other\np.f()",
        "import other as p\np.f()",
        "from other import *\np.f()",
        "p.f = other\np.f()",
        "def test():\n import other as p\n p.f()",
    ] {
        assert!(
            links(&format!("import pkg as p\n{bad}\n"), export).is_empty(),
            "{bad}"
        );
    }
    for bad in ["f = other", "def f(): pass", "class f: pass"] {
        assert!(
            links(simple, &format!("{export}{bad}\n")).is_empty(),
            "{bad}"
        );
    }
    assert!(links(simple, "").is_empty());
    assert!(links("from pkg import api as p\np.f()", "import other as api").is_empty());
}

#[test]
fn discovery_distinguishes_field_mentions_and_indirect_tests() {
    let a = Fixture::new("state");
    a.write("src/pkg/api.py","def fmt(): return 1\nclass Error:\n def load(self):\n  self.value: int = fmt()\n def display(self): return self.value\n");
    a.write(
        "tests/check.py",
        "def test_display():\n obj.load()\n assert obj.value\n",
    );
    let view = a
        .read()
        .unwrap()
        .discover("src/pkg/api.py", "fmt", None, None)
        .unwrap();
    assert_eq!(view.leads.assignments.first().unwrap().line, 4);
    assert_eq!(
        view.leads.field_mentions.first().unwrap().owner,
        "Error.display"
    );
    assert_eq!(
        view.leads.other_receivers.first().unwrap().spelling,
        "obj.value"
    );
    assert_eq!(view.leads.indirect_tests.len(), 1);
    assert!(view.review_required && !view.complete && view.calls.direct_tests.is_empty());
}

#[test]
fn discovery_command_is_read_only_stable_and_rejects_stale_scans() {
    let a = Fixture::new("cli");
    a.write(
        "src/pkg/api.py",
        "raise Exception('not executed')\ndef read(): return 1\n",
    );
    let invoke = |lang: &str, extra: &[&str]| {
        std::process::Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
            .args(["deconvolute", "discover", "--root"])
            .arg(&a.0)
            .args([
                "--lang",
                lang,
                "--source-root",
                "src",
                "--test-root",
                "tests",
                "--reference",
                "pyproject.toml",
                "--file",
                "src/pkg/api.py",
                "--function",
                "read",
            ])
            .args(extra)
            .output()
            .unwrap()
    };
    let first = invoke("python", &[]);
    assert!(
        first.status.success() && first.stderr.is_empty(),
        "{:?}",
        first
    );
    assert_eq!(first.stdout, invoke("python", &[]).stdout);
    let report: serde_json::Value = serde_json::from_slice(&first.stdout).unwrap();
    assert_eq!(report["receipt"], "responsibility-discovery-v1");
    assert_eq!(report["complete"], false);
    assert_eq!(report["visited"], 2);
    assert!(!String::from_utf8_lossy(&first.stdout).contains("not executed"));
    for language in ["rust", "java", "typescript"] {
        let output = invoke(language, &[]);
        assert_eq!(output.status.code(), Some(3));
        assert!(output.stdout.is_empty());
        assert_eq!(String::from_utf8(output.stderr).unwrap(),format!(
            "error: invalid value '{language}' for '--lang <LANG>'\n  [possible values: python]\n\nFor more information, try '--help'.\n"
        ));
    }
    a.write("tests/check.py", "pass # changed");
    let stale = invoke(
        "python",
        &["--expect-snapshot", report["snapshot"].as_str().unwrap()],
    );
    assert!(!stale.status.success() && stale.stdout.is_empty());
    assert!(String::from_utf8_lossy(&stale.stderr).contains("stale"));
}
