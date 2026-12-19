use super::*;
const LEDGER: &str = ".kiro/steps/ledger.jsonl";

impl Case {
    // Write only a commit object. Keep main at the candidate for record.
    fn object(&self) -> String {
        self.r.git(&["add", OUT, VERDICT, LEDGER]);
        let tree = self.r.git(&["write-tree"]);
        self.r
            .git(&["commit-tree", &tree, "-p", "HEAD", "-m", "evidence"])
    }
    fn guard(&self, revision: &str, code: i32) -> String {
        let r = Command::new(&self.r.binary)
            .current_dir(&self.r.dir)
            .env("LESSCODE_REVIEW_REVISION", &self.base)
            .args(["step", "guard", "--branch", "main", "--revision", revision])
            .output()
            .unwrap();
        let log = format!(
            "{}{}",
            String::from_utf8_lossy(&r.stdout),
            String::from_utf8_lossy(&r.stderr)
        );
        assert_eq!(r.status.code(), Some(code), "{log}");
        log
    }
    fn neither(&self, reason: &str) {
        let before = fs::read(self.r.dir.join(LEDGER)).unwrap();
        let record = self.run("record", 1);
        assert!(record.contains(reason), "{record}");
        let guard = self.guard(&self.object(), 1);
        assert!(guard.contains(reason), "{guard}");
        assert_eq!(before, fs::read(self.r.dir.join(LEDGER)).unwrap());
    }
    fn selected(&self) -> std::path::PathBuf {
        self.r
            .dir
            .join(".git/lesscode/attempts")
            .join(sha(SPEC.as_bytes()))
            .join("expected.json")
    }
    fn replace(&self, doc: &Value, decision: &Value) {
        let mut v = decision.clone();
        let data = doc.to_string();
        let hash = sha(data.as_bytes());
        v["comparison"]["manifest_sha256"] = json!(hash);
        v["comparison"]["handoff"]["manifest"] = json!(hash);
        self.r.write(OUT, &data);
        self.r
            .write(VERDICT, &serde_json::to_string_pretty(&v).unwrap());
    }
}

#[test]
fn partial_reaches_both_readers_and_cannot_be_promoted() {
    let c = Case::new("partial-reader", "silent");
    c.run("plan", 0);
    c.run("check", 2);
    assert!(c.run("record", 1).contains("partial observation"));
    assert!(!c.r.dir.join(LEDGER).exists());
    c.r.write(
        LEDGER,
        "{\"date\":\"2026-12-19\",\"previous\":\"\",\"result\":\"accepted\"}\n",
    );
    c.neither("partial observation");
    let mut doc = c.read(OUT);
    let mut v = c.read(VERDICT);
    doc["open"] = json!([]);
    doc["invocation"]["open"] = json!([]);
    doc["invocation"]["status"] = json!("complete");
    v["result"] = json!("accepted");
    v["comparison"]["publication"] = json!("verified");
    c.replace(&doc, &v);
    c.neither("unselected");
}

#[test]
fn committed_and_working_readers_require_the_selected_bytes() {
    let c = Case::new("selected-reader", "active");
    c.run("plan", 0);
    c.run("check", 0);
    let old = c.read(OUT);
    let earlier = c.read(VERDICT);
    c.run("check", 0);
    let doc = c.read(OUT);
    let verdict = c.read(VERDICT);
    let original = fs::read(c.r.dir.join(VERDICT)).unwrap();
    assert_ne!(old["run"], doc["run"]);
    assert_eq!(doc["invocation"]["status"], "complete");
    c.run("record", 0);
    let ledger = fs::read(c.r.dir.join(LEDGER)).unwrap();
    c.run("record", 0);
    assert_eq!(ledger, fs::read(c.r.dir.join(LEDGER)).unwrap());
    let published = c.object();
    c.guard(&published, 0);
    c.replace(&old, &earlier);
    c.neither("unselected");
    for (key, value) in [
        ("/invocation/schema", json!("unknown")),
        ("/observations/base/calls", json!([])),
        (
            "/observations/step/calls",
            old["observations"]["step"]["calls"].clone(),
        ),
        ("/plan/step_source", json!("wrong")),
        ("/observations/step/calls/0/states", json!([42])),
        ("/observations/step/calls/0/loaded/1", json!("another file")),
    ] {
        let mut changed = doc.clone();
        *changed.pointer_mut(key).unwrap() = value;
        c.replace(&changed, &verdict);
        c.neither("unselected");
    }
    // Guard reads Git objects. An unavailable launcher cannot start during either read.
    c.r.write("worker", "unavailable");
    c.guard(&published, 0);
    c.replace(&doc, &verdict);
    // Re-encoding the verdict changes key order. Only the original bytes restore it.
    c.neither("unselected");
    fs::write(c.r.dir.join(VERDICT), original).unwrap();
    c.run("record", 0);
    c.guard(&c.object(), 0);
    c.r.write("worker", "active");
    let saved = fs::read(c.selected()).unwrap();
    fs::remove_file(c.selected()).unwrap();
    c.neither("no expected attempt");
    fs::write(c.selected(), saved).unwrap();
    c.r.write(SOURCE, "uncommitted source");
    c.run("check", 3);
    c.r.write(SOURCE, APP);
    c.neither("stale or invalid attempt");
}

#[test]
fn fresh_checkout_rechecks_without_private_state() {
    let c = Case::new("original-reader", "active");
    c.run("plan", 0);
    c.run("check", 0);
    c.run("record", 0);
    c.r.git(&["add", OUT, VERDICT, LEDGER]);
    c.r.git(&["commit", "-qm", "publish"]);
    c.guard("HEAD", 0);
    let root = c.r.dir.parent().unwrap();
    c.r.git(&[
        "clone",
        "-q",
        "--no-local",
        ".",
        root.join("clone").to_str().unwrap(),
    ]);
    let clone = Case {
        base: c.base.clone(),
        r: Repo {
            dir: root.join("clone"),
            binary: c.r.binary.clone(),
            work: root.join("replay"),
        },
    };
    assert!(!clone.selected().exists());
    assert!(clone.guard("HEAD", 1).contains("no expected attempt"));
    clone.r.git(&["reset", "--keep", "HEAD^"]);
    clone.run("plan", 0);
    clone.run("check", 0);
    clone.run("record", 0);
    clone.guard(&clone.object(), 0);
}
