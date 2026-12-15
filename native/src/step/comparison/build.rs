//! Rebuild in a private Cargo home using only locally cached, locked archives.
//! No unpacked sources, compiler overrides or project Cargo config are shared.
use super::{capture, sha256_hex, BuildIdentity, Digests, Failure};
use crate::adapters::rust::threshold::effects::VERSION;
use serde_json::Value;
use std::collections::BTreeMap;
use std::fs;
use std::os::unix::fs::symlink;
use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::time::Instant;

const FLAGS: &[&str] = &[
    "build",
    "--locked",
    "--offline",
    "--bin",
    "lesscode-model",
    "--target-dir",
    "../target",
    "--message-format=json",
];

fn tool(s: impl std::fmt::Display) -> Failure {
    Failure::Tool(s.to_string())
}

fn command(program: &str, root: &Path) -> Command {
    let mut cmd = Command::new(program);
    cmd.current_dir(root.join("source")).env_clear();
    for key in ["PATH", "HOME", "RUSTUP_HOME", "RUSTUP_TOOLCHAIN"] {
        if let Some(value) = std::env::var_os(key) {
            cmd.env(key, value);
        }
    }
    cmd.env("CARGO_HOME", root.join("cargo"));
    cmd
}

fn invoke(cmd: Command, deadline: Instant) -> Result<Output, Failure> {
    capture::run(cmd, &[], deadline).map_err(|e| match e {
        Failure::Process(reason) => Failure::Tool(reason),
        other => other,
    })
}

fn version(program: &str, root: &Path, deadline: Instant) -> Result<String, Failure> {
    let mut cmd = command(program, root);
    cmd.arg("-vV");
    let output = invoke(cmd, deadline)?;
    let version = String::from_utf8(output.stdout).map_err(tool)?;
    if !output.status.success()
        || !version.starts_with(&format!("{program} 1.98.1 "))
        || !version
            .lines()
            .any(|line| line == "host: x86_64-unknown-linux-gnu")
    {
        return Err(tool(format!(
            "{program}: require Rust 1.98.1 on Linux x64, got {version} {}",
            String::from_utf8_lossy(&output.stderr)
        )));
    }
    Ok(version)
}

fn registry() -> Result<PathBuf, Failure> {
    let home = std::env::var_os("CARGO_HOME")
        .map(PathBuf::from)
        .or_else(|| std::env::home_dir().map(|h| h.join(".cargo")))
        .ok_or_else(|| tool("missing project Cargo home"))?;
    home.join("registry")
        .canonicalize()
        .map_err(|e| tool(format!("offline Cargo registry: {e}")))
}

fn dependencies(root: &Path) -> Result<BTreeMap<String, String>, Failure> {
    let lock = fs::read_to_string(root.join("source/Cargo.lock"))?;
    let document = lock.parse::<toml_edit::DocumentMut>().map_err(tool)?;
    let packages = document["package"]
        .as_array_of_tables()
        .ok_or_else(|| tool("no locked packages"))?;
    let registry = registry()?;
    let dest = root.join("cargo/registry");
    let cache = Path::new("cache/index.crates.io-1949cf8c6b5b557f");
    fs::create_dir_all(dest.join(cache))?;
    symlink(registry.join("index"), dest.join("index"))?;
    let mut checksums = BTreeMap::new();
    // The full Cargo.lock digest has already been checked by build_inputs.
    for package in packages {
        if !package.contains_key("source") {
            continue;
        }
        let field = |key: &str| {
            package[key]
                .as_str()
                .ok_or_else(|| tool(format!("invalid lock {key}")))
        };
        let file = format!("{}-{}.crate", field("name")?, field("version")?);
        let path = cache.join(&file);
        let data = fs::read(registry.join(&path))
            .map_err(|e| tool(format!("offline project dependency {file}: {e}")))?;
        let digest = sha256_hex(&data);
        if digest != field("checksum")? {
            return Err(tool(format!(
                "project dependency checksum mismatch: {file}"
            )));
        }
        fs::write(dest.join(path), data)?;
        checksums.insert(file, digest);
    }
    Ok(checksums)
}

fn artifact(output: Output, executable: &Path) -> Result<(), Failure> {
    let mut found = false;
    for line in output
        .stdout
        .split(|b| *b == b'\n')
        .filter(|l| !l.is_empty())
    {
        let msg: Value = serde_json::from_slice(line).map_err(tool)?;
        if msg["reason"] == "compiler-message"
            && matches!(
                msg["target"]["name"].as_str(),
                Some("lesscode_model" | "lesscode-model")
            )
            && msg["message"]["level"] == "error"
        {
            return Err(Failure::Project(
                msg["message"]["rendered"]
                    .as_str()
                    .unwrap_or("project compilation failed")
                    .into(),
            ));
        }
        if msg["reason"] == "compiler-artifact"
            && msg["target"]["name"] == "lesscode-model"
            && msg["executable"]
                .as_str()
                .and_then(|path| fs::canonicalize(path).ok())
                .as_deref()
                == Some(executable)
        {
            found = true;
        }
    }
    if !output.status.success() || !found {
        return Err(tool(format!(
            "offline project build {}: {}",
            output.status,
            String::from_utf8_lossy(&output.stderr)
        )));
    }
    Ok(())
}

pub(super) fn compile(
    root: &Path,
    revision: String,
    inputs: Digests,
    deadline: Instant,
) -> Result<(BuildIdentity, capture::Image), Failure> {
    for parent in root.ancestors() {
        for name in [".cargo/config", ".cargo/config.toml", "Cargo.toml"] {
            if parent.join(name).try_exists()? {
                return Err(Failure::Input(format!(
                    "ambient build input {}",
                    parent.join(name).display()
                )));
            }
        }
    }
    let rustc = version("rustc", root, deadline)?;
    let cargo = version("cargo", root, deadline)?;
    let dependencies = dependencies(root)?;
    let mut cmd = command("cargo", root);
    cmd.args(FLAGS);
    let executable = root.join("target/debug/lesscode-model");
    artifact(invoke(cmd, deadline)?, &executable)?;
    let bytes = fs::read(&executable)?;
    let image = capture::Image::new(executable, &bytes)?;
    let identity = BuildIdentity {
        revision,
        inputs,
        observer: VERSION,
        rustc,
        cargo,
        flags: FLAGS,
        dependencies,
        executable_sha256: sha256_hex(&bytes),
    };
    Ok((identity, image))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn unavailable_project_tool_is_not_a_project_rejection() {
        let deadline = Instant::now() + std::time::Duration::from_secs(2);
        let result = invoke(Command::new("/no-such-tool/rustc"), deadline);
        assert!(matches!(result,Err(Failure::Tool(why)) if why.contains("rustc")));
    }
}
