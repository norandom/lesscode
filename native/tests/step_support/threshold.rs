//! Linux-only test harness. The installed binary never imports this module.
use lesscode_core::specimen_runner::sha256_hex_bytes;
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
    for revision in [BASE, FIRST, LITERAL, PIN, REPAIR] {
        let git = |args: &[&str]| run(Command::new("git").current_dir(&repo).args(args)).unwrap();
        git(&["checkout", "--quiet", "--detach", revision]);
        assert_eq!(git(&["rev-parse", "HEAD"]).trim(), revision);
        assert!(git(&["status", "--porcelain"]).is_empty());
        if revision == PIN {
            assert_eq!(
                git(&["diff", "--name-only", "HEAD^", "HEAD"]).trim(),
                "tests/measure.rs"
            );
        }
    }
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
