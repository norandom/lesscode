//! Linux-only test harness. The installed binary never imports this module.
use lesscode_core::specimen_runner::sha256_hex_bytes;
use serde_json::Value;
use std::fs;
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::{AtomicUsize, Ordering};

const ARCHIVE: &str = "../docs/research/2026-12-15/sg56/receipts.tar.xz";
const SHA256: &str = "3b08cb90ae47b483a99a898c3280cca19296523b2219b21ec9721f0f75532cdd";
const BASE: &str = "965b1551938a27ec3e44e23301e50b833800e7e7";
const FIRST: &str = "24da6aa9b4b95ef95fa94f0197f60f91c889df97";
const LITERAL: &str = "1975c0c1bf4f13169638a0a65bd0cd9ec43ceb0f";
const PIN: &str = "70873e59a0ec9e45bf31f3eede3f01563529659f";
const REPAIR: &str = "09c1960c335750ebb908b46783752501e57082de";

struct Trial(PathBuf);

impl Trial {
    fn new() -> Self {
        static NEXT: AtomicUsize = AtomicUsize::new(0);
        let n = NEXT.fetch_add(1, Ordering::Relaxed);
        let path = std::env::temp_dir().join(format!("lesscode-sg56-{}-{n}", std::process::id()));
        fs::create_dir(&path).unwrap();
        Self(path)
    }
}

impl Drop for Trial {
    fn drop(&mut self) {
        fs::remove_dir_all(&self.0).unwrap();
    }
}

#[test]
fn recover_reviewed_history() {
    let trial = Trial::new();
    let repo = trial.0.join("repo");
    recover(&trial.0).unwrap();
    let git = |args: &[&str]| run(Command::new("git").current_dir(&repo).args(args)).unwrap();
    let pin_files = git(&["diff-tree", "--no-commit-id", "--name-only", "-r", PIN]);
    assert_eq!(pin_files.trim(), "tests/measure.rs");
    for revision in [BASE, FIRST, LITERAL, PIN, REPAIR] {
        git(&["checkout", "--quiet", "--detach", revision]);
        assert_eq!(git(&["rev-parse", "HEAD"]).trim(), revision);
        assert!(git(&["status", "--porcelain"]).is_empty());
        check_observer(&repo.join("src/main.rs")).unwrap();
    }
    check_archive(&trial.0);
}

#[test]
fn preparation_identifies_changed_input_and_missing_tool() {
    let trial = Trial::new();
    let path = trial.0.join("receipt");
    fs::write(&path, "changed").unwrap();
    assert!(verify(&path, SHA256).unwrap_err().contains("receipt"));
    let absent = trial.0.join("missing-git");
    assert!(run(&mut Command::new(absent))
        .unwrap_err()
        .contains("missing-git"));
}

fn run(command: &mut Command) -> Result<String, String> {
    let result = command.output().map_err(|e| format!("{command:?}: {e}"))?;
    if !result.status.success() {
        return Err(format!(
            "{command:?}: {}",
            String::from_utf8_lossy(&result.stderr)
        ));
    }
    Ok(String::from_utf8_lossy(&result.stdout).into_owned())
}

fn verify(path: &Path, expected: &str) -> Result<(), String> {
    let bytes = fs::read(path).map_err(|e| format!("read {}: {e}", path.display()))?;
    if sha256_hex_bytes(&bytes) != expected {
        return Err(format!("digest mismatch for {}", path.display()));
    }
    Ok(())
}

fn recover(dest: &Path) -> Result<(), String> {
    let archive = Path::new(env!("CARGO_MANIFEST_DIR")).join(ARCHIVE);
    verify(&archive, SHA256)?;
    run(Command::new("tar")
        .current_dir(dest)
        .arg("-xJf")
        .arg(archive))?;
    let manifest = fs::read_to_string(dest.join("SUMS")).map_err(|e| format!("SUMS: {e}"))?;
    if manifest.lines().count() != 926 {
        return Err("incomplete SG56 archive".into());
    }
    for line in manifest.lines() {
        let (hash, path) = line.split_once("  ").ok_or("invalid SG56 checksum")?;
        verify(&dest.join(path), hash)?;
    }
    run(Command::new("git").current_dir(dest).args([
        "clone",
        "--quiet",
        "--no-checkout",
        "reviewed/a/history.bundle",
        "repo",
    ]))?;
    Ok(())
}

/// Use the full project snapshot from 5140161, separate from the nine-test Git fixture.
/// Supply its isolated root and local solver after populating the locked Cargo cache.
#[test]
#[ignore = "requires SG56_FULL and SG56_Z3 in the offline Rust project stage"]
fn original_measurement_suite() {
    let root = PathBuf::from(std::env::var_os("SG56_FULL").expect("SG56_FULL"));
    let solver = PathBuf::from(std::env::var_os("SG56_Z3").expect("SG56_Z3"));
    verify(
        &solver,
        "5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5",
    )
    .unwrap();
    let version = run(Command::new(&solver).arg("--version")).unwrap();
    assert_eq!(version.trim(), "Z3 version 4.8.12 - 64 bit");
    let rustc = run(Command::new("rustc").arg("--version")).unwrap();
    assert!(rustc.starts_with("rustc 1.98.1 "), "{rustc}");
    verify_full_snapshot(&root);
    let output = Command::new("cargo")
        .current_dir(root.join("model"))
        .args([
            "nextest",
            "run",
            "--locked",
            "--offline",
            "--test",
            "measure",
            "--no-fail-fast",
            "-j",
            "5",
        ])
        .output()
        .expect("run the full measurement suite");
    let log = String::from_utf8_lossy(&output.stderr);
    assert!(
        output.status.success() && log.contains("18 tests run: 18 passed, 0 skipped"),
        "{log}"
    );
}

// Hash every source and lockfile in the original git archive, including the
// native path dependency. Only Cargo build output may vary between replays.
fn verify_full_snapshot(root: &Path) {
    let mut files = Vec::new();
    let mut pending = vec![root.join("native"), root.join("model"), root.join(".kiro")];
    while let Some(path) = pending.pop() {
        let relative = path.strip_prefix(root).unwrap().to_str().unwrap();
        let kind = path.symlink_metadata().unwrap().file_type();
        if kind.is_file() {
            files.push(relative.to_owned());
            continue;
        }
        assert!(kind.is_dir(), "{relative}");
        if !matches!(relative, "native/target" | "model/target") {
            pending.extend(fs::read_dir(path).unwrap().map(|e| e.unwrap().path()));
        }
    }
    files.sort();
    let mut manifest = String::new();
    for file in files {
        let digest = sha256_hex_bytes(&fs::read(root.join(&file)).unwrap());
        manifest.push_str(&format!("{digest}  {file}\n"));
    }
    assert_eq!(
        sha256_hex_bytes(manifest.as_bytes()),
        "7cd4a051880dafb573896e9f01673f6529703cd8afb43ee04723864ccecc6c02",
        "full project inputs changed since 5140161"
    );
}

#[test]
fn altered_observer_and_public_record_are_refused() {
    let trial = Trial::new();
    let observer = trial.0.join("main.rs");
    fs::write(&observer, "fn main() {}").unwrap();
    let expected = crate::domain::predict(&oracle::Model::Original, &[1, 0, 0, 1, 1]);
    let mut altered = expected.clone();
    assert_eq!(altered[2], 0);
    altered[2] = Value::from(3);
    assert!(check_observer(&observer).is_err());
    assert!(compare_record(&expected, &altered, 5).is_err());
}

fn check_observer(observer: &Path) -> Result<(), String> {
    verify(
        observer,
        "7dd71a590906edcee15467124e48612eb230de03a8e833a2933e7df26ca925f3",
    )
}

fn compare_record(expected: &Value, actual: &Value, row: usize) -> Result<(), String> {
    if expected != actual {
        return Err(format!(
            "public record {row}: expected {expected}, found {actual}"
        ));
    }
    Ok(())
}

pub(super) mod oracle {
    pub enum Model {
        Original,
        Missed,
        Literal,
    }

    impl Model {
        pub fn stop(&self, failed: u32, trials: u32) -> bool {
            failed > trials / 5
        }

        pub fn verdict(&self, input: &[u32]) -> &'static str {
            let [trials, failed, first, passed, quick] = *input else {
                panic!("unexpected count tuple {input:?}");
            };
            let ran = trials - failed;
            // Each fault affects only the zero-run predicate. The stop
            // predicate and integer cutoffs remain independently fixed.
            let no_result = match self {
                Self::Original => ran == 0,
                Self::Missed => ran <= 1,
                Self::Literal => ran == 1,
            };
            if no_result || self.stop(failed, trials) {
                return "NoVerdict";
            }
            if quick == 1 {
                return match passed {
                    p if p == trials => "GoodEnoughSoFar",
                    p if u64::from(p) > 2 * u64::from(ran) / 5 => "Undecided",
                    _ => "NotGoodEnough",
                };
            }
            if ran - first <= ran / 4 {
                "GoodEnoughDirect"
            } else if ran - passed <= ran / 10 {
                "GoodEnoughWithRepair"
            } else {
                "NotGoodEnoughAsIs"
            }
        }
    }
}

fn check_archive(root: &Path) {
    use oracle::Model::{Literal, Missed, Original};
    let reviewed = root.join("reviewed");
    let projection = include_bytes!("../../../docs/research/2026-12-15/sg56/domain.rs");
    assert_eq!(
        fs::read(reviewed.join("engine/src/domain.rs")).unwrap(),
        projection
    );
    let inputs = crate::domain::cases();
    assert_eq!(inputs.len(), 4109);
    assert_eq!(
        inputs
            .iter()
            .collect::<std::collections::BTreeSet<_>>()
            .len(),
        inputs.len()
    );
    let mut total = 0;
    for (run, side, model) in [
        ("missed", "base", Original),
        ("missed", "step", Missed),
        ("literal", "step", Literal),
        ("repair", "step", Original),
        ("repeat", "step", Original),
    ] {
        let dir = reviewed.join("out").join(run);
        let frozen = fs::read(dir.join("inputs.json")).unwrap();
        assert_eq!(
            serde_json::from_slice::<Vec<Vec<u32>>>(&frozen).unwrap(),
            inputs
        );
        let diagnostics = fs::read(dir.join(format!("{side}.stderr"))).unwrap();
        assert!(diagnostics.is_empty(), "{run}/{side} emitted diagnostics");
        let text = fs::read_to_string(dir.join(format!("{side}.jsonl"))).unwrap();
        assert_eq!(text.lines().count(), inputs.len());
        for (i, line) in text.lines().enumerate() {
            let expected = crate::domain::predict(&model, &inputs[i]);
            let actual: Value = serde_json::from_str(line).unwrap();
            compare_record(&expected, &actual, i).unwrap_or_else(|e| panic!("{run}/{side} {e}"));
            total += 1;
        }
    }
    assert_eq!(total, 20_545);
}

#[test]
fn package_refuses_a_python_helper_or_fallback() {
    let trial = Trial::new();
    let cli = Path::new(env!("CARGO_BIN_EXE_lesscode-core"));
    let binary = trial.0.join("lesscode-core");
    fs::copy(cli, &binary).unwrap();
    let helper = trial.0.join("setup.py");
    fs::write(&helper, "unexpected helper").unwrap();
    assert!(check_package(&trial.0, cli).is_err());
    fs::remove_file(helper).unwrap();
    fs::write(binary, "#!/usr/bin/env python3\n").unwrap();
    assert!(check_package(&trial.0, cli).is_err());
}

fn check_package(package: &Path, cli: &Path) -> Result<(), String> {
    let binary = package.join("lesscode-core");
    let entries = fs::read_dir(package).map_err(|e| e.to_string())?;
    if entries.count() != 1 || !binary.symlink_metadata().is_ok_and(|m| m.is_file()) {
        return Err("only the locked native CLI belongs in the SG56 package".into());
    }
    let bytes = fs::read(&binary).map_err(|e| e.to_string())?;
    if !bytes.starts_with(b"\x7fELF") || bytes != fs::read(cli).map_err(|e| e.to_string())? {
        return Err("installed CLI differs from the native build".into());
    }
    Ok(())
}

#[cfg(target_arch = "x86_64")]
#[test]
#[ignore = "the Linux Dagger lane supplies a fresh filesystem and chroot"]
fn installed_help_without_python() {
    let trial = Trial::new();
    let cli = Path::new(env!("CARGO_BIN_EXE_lesscode-core"));
    let package = trial.0.join("package");
    fs::create_dir(&package).unwrap();
    fs::copy(cli, package.join("lesscode-core")).unwrap();
    check_package(&package, cli).unwrap();

    // Only the installed CLI and the Bookworm dynamic runtime enter this root.
    // The Rust test runner, project, solver and compiler stay outside it.
    let root = trial.0.join("root");
    let bin = root.join("home/tester/.local/bin");
    fs::create_dir_all(&bin).unwrap();
    let exe = "/home/tester/.local/bin/lesscode-core";
    fs::copy(package.join("lesscode-core"), bin.join("lesscode-core")).unwrap();
    check_package(&bin, cli).unwrap();
    for lib in [
        "lib64/ld-linux-x86-64.so.2",
        "lib/x86_64-linux-gnu/libgcc_s.so.1",
        "lib/x86_64-linux-gnu/libc.so.6",
    ] {
        let target = root.join(lib);
        fs::create_dir_all(target.parent().unwrap()).unwrap();
        fs::copy(Path::new("/").join(lib), target).unwrap();
        println!("runtime /{lib}");
    }
    println!(
        "package {exe} SHA-256 {}",
        sha256_hex_bytes(&fs::read(cli).unwrap())
    );
    for args in [vec!["--help"], vec!["step", "plan", "--help"]] {
        let mut cmd = Command::new("/usr/sbin/chroot");
        cmd.env_clear()
            .arg("--userspec=65532:65532")
            .arg(&root)
            .arg(exe)
            .args(args);
        println!("launch {cmd:?}");
        let help = run(&mut cmd).unwrap();
        assert!(
            help.contains("Usage:") && help.contains("lesscode-core"),
            "{help}"
        );
        println!("{help}");
    }
}

#[test]
#[ignore = "requires the reviewed local SG56_Z3 executable"]
fn solver_checks_each_use_and_keeps_real_answers() {
    use lesscode_core::adapters::driver::solver::Solver;
    let trial = Trial::new();
    let path = trial.0.join("z3");
    let open = |p: &Path| Solver::preflight(p, &trial.0);
    assert!(open(Path::new("z3")).unwrap_err().contains("absolute"));
    assert!(open(&path).unwrap_err().contains("Cannot read"));
    fs::copy(std::env::var_os("SG56_Z3").unwrap(), &path).unwrap();
    let solver = open(&path).unwrap();
    for (name, value) in [("possible", true), ("impossible", false)] {
        let query = format!("(assert {value})\n(check-sat)\n");
        assert_eq!(solver.satisfiable(name, &query).unwrap(), value);
        let read = |ext| fs::read_to_string(trial.0.join(format!("{name}.{ext}"))).unwrap();
        assert_eq!(read("smt2"), query);
        assert_eq!(read("txt").trim(), if value { "sat" } else { "unsat" });
        let receipt: Value = serde_json::from_str(&read("command.json")).unwrap();
        assert_eq!(receipt["limit_seconds"], 10);
        assert_eq!(receipt["timed_out"], false);
        assert_eq!(receipt["argv"][0], path.to_str().unwrap());
    }
    fs::write(&path, "#!/bin/sh\ntouch ran\n").unwrap();
    assert!(open(&path).unwrap_err().contains("SHA-256"));
    assert!(solver
        .ask("changed", "(check-sat)")
        .unwrap_err()
        .contains("SHA-256"));
    assert!(!trial.0.join("ran").exists());
}

#[test]
#[ignore = "requires the reviewed local SG56_Z3 executable"]
fn supplied_target_still_runs_independently() {
    use serde_json::json;
    let trial = Trial::new();
    let target = trial.0.join("target.json");
    let out = trial.0.join("out");
    let arm = |label| {
        json!({"label":label, "expression":"true",
        "command":["sh","-c",r#"echo '{"reports":[{"id":0,"value":true}]}' > "$1""#,"arm","{output}"]})
    };
    let config = json!({
        "solver":{"path":std::env::var("SG56_Z3").unwrap(),
            "sha256":"5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5"},
        "symbols":[{"name":"x","min":0,"max":0}], "case":{"id":"{id}","x":"{x}"},
        "arms":[arm("original"),arm("same")], "compare":[["original","same"]]
    });
    fs::write(&target, config.to_string()).unwrap();
    let result = run(Command::new(env!("CARGO_BIN_EXE_lesscode-core"))
        .args(["deconvolute", "bound-check", "--target"])
        .arg(target)
        .arg("--out")
        .arg(out))
    .unwrap();
    let receipt: Value = serde_json::from_str(&result).unwrap();
    assert_eq!(receipt["comparisons"][0]["verdict"], "same");
}

fn snapshot(root: &Path, revision: &str) -> String {
    run(Command::new("git")
        .current_dir(root.join("repo"))
        .args(["show", &format!("{revision}:src/measure.rs")]))
    .unwrap()
}

#[test]
fn derive_each_reviewed_decision_from_its_own_source() {
    use lesscode_core::adapters::rust::threshold::derive;
    use oracle::Model::{Literal, Missed, Original};

    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let renamed = "c402bdc821d340af95aa99dd91fe7713eaf24d4d";
    for (revision, expected) in [
        (BASE, Original),
        (FIRST, Missed),
        (LITERAL, Literal),
        (renamed, Original),
        (REPAIR, Original),
    ] {
        let model = derive(&snapshot(&trial.0, revision)).unwrap();
        for input in crate::domain::cases() {
            if let [t, mask] = input[..] {
                check_stops(&model, &expected, t, mask);
            } else {
                assert_eq!(
                    model.verdict(&input).unwrap(),
                    expected.verdict(&input),
                    "{revision} {input:?}"
                );
            }
        }
    }
}

fn check_stops(
    model: &lesscode_core::adapters::rust::threshold::Model,
    oracle: &oracle::Model,
    trials: u32,
    mask: u32,
) {
    let mut failed = 0;
    let mut passed = 0;
    for i in 0..trials {
        let stop = model.stop(failed, trials).unwrap();
        assert_eq!(stop, oracle.stop(failed, trials), "{trials} {mask} at {i}");
        if stop {
            break;
        }
        let failure = (mask >> i) & 1;
        failed += failure;
        passed += 1 - failure;
    }
    let counts = [trials, trials - passed, passed, passed, 0];
    assert_eq!(model.verdict(&counts).unwrap(), oracle.verdict(&counts));
}

#[test]
fn derive_tracks_changed_predicates_and_local_bindings() {
    use lesscode_core::adapters::rust::threshold::derive;
    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let source = snapshot(&trial.0, BASE);
    let original = derive(&source).unwrap();
    let inclusive = derive(&source.replace(") > u64", ") >= u64")).unwrap();
    let bound = derive(
        &source
            .replace("let ran =", "let total = counts.trials; let ran =")
            .replace("counts.trials - counts.not_run", "total - counts.not_run"),
    )
    .unwrap();
    let fifth = [5, 1, 4, 4, 0];
    assert!(inclusive.stop(1, 5).unwrap());
    assert_eq!(inclusive.verdict(&fifth).unwrap(), "NoVerdict");
    for model in [original, bound] {
        assert!(model.verdict(&[0, 1, 0, 0, 0]).is_err());
        assert!(model.verdict(&[1, 0, 1, 0, 0]).is_err());
        assert!(model.stop(2, 1).is_err());
        assert!(!model.stop(1, 5).unwrap());
        assert_eq!(model.verdict(&fifth).unwrap(), "GoodEnoughDirect");
        assert!(model.stop(u32::MAX / 5 + 1, u32::MAX).unwrap());
        assert!(!model.stop(u32::MAX / 5, u32::MAX).unwrap());
    }
}

#[test]
fn derive_rejects_unexplained_operations_at_the_source() {
    use lesscode_core::adapters::rust::threshold::derive;
    let trial = Trial::new();
    recover(&trial.0).unwrap();
    let original = snapshot(&trial.0, BASE);
    for (before, after) in [
        ("part: u32", "part: u16"),
        ("part: u32", "whole: u32"),
        ("u64::from(part)", "part"),
        ("u64::from(part)", "u64::from(part) * u64::from(part)"),
        ("ran == 0", "ran == 4294967296"),
        ("ran == 0", "ran == mystery()"),
        ("if ran == 0", "let ran = 0; if ran == 0"),
        ("if quick {", "while quick {"),
        ("break;", "continue;"),
    ] {
        let line = original[..original.find(before).unwrap()].lines().count();
        let gap = derive(&original.replacen(before, after, 1)).unwrap_err();
        assert_eq!(gap.line, line, "{after} {gap:?}");
        assert!(gap.column > 0 && !gap.reason.is_empty(), "{after}");
    }
}
