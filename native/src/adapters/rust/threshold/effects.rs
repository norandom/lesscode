//! Static effect coverage for the isolated R289 specimen. The planner binds
//! the toolchain separately. This receipt alone cannot establish equivalence.
pub use super::record::{Record, OBSERVATIONS, VERSION};
use super::{derive, Model};
use crate::receipt::sha256_hex;
use serde::Serialize;
use std::fs;
use std::ops::Range;
use std::path::Path;

const ENTRY: &str = "src/main.rs";
pub(crate) const MEASURE: &str = "src/measure.rs";
const PROJECTION: &str = "review/project.rs";

/// Count all threshold helper definitions before the verdict separately
/// from the entire measured scope, which includes their callers.
pub(crate) fn helpers(source: &str) -> Result<&str, String> {
    use syn::spanned::Spanned;
    let file = syn::parse_file(source).map_err(|e| e.to_string())?;
    let (items, _) = super::boundaries(&file).map_err(|e| e.reason.to_owned())?;
    let functions = &file.items[items];
    let verdict = functions
        .iter()
        .position(|item| matches!(item, syn::Item::Fn(f) if f.sig.ident == "verdict"))
        .ok_or("missing verdict")?;
    let start = functions[0].span().byte_range().start;
    let end = functions[verdict].span().byte_range().start;
    source
        .get(start..end)
        .ok_or_else(|| "invalid helper span".into())
}

pub const SOURCES: [&str; 8] = [
    "src/error.rs",
    "src/lib.rs",
    ENTRY,
    MEASURE,
    "src/protocol.rs",
    "src/repair.rs",
    "src/request.rs",
    "src/taskset.rs",
];

#[derive(Debug, Serialize)]
pub struct Coverage {
    #[serde(skip)]
    pub model: Model,
    observer: &'static str,
    pub observations: [&'static str; 10],
    modeled: Vec<Region>,
    invariants: Vec<Region>,
}

#[derive(Debug, Serialize)]
struct Region {
    path: &'static str,
    bytes: Range<usize>,
    operations: &'static str,
    sha256: String,
}

// Reviewed v1 hashes are independent of either side of the comparison.
type Pin = (&'static str, &'static str, &'static str);

const FIXED: [Pin; 10] = [
    (
        "src/error.rs",
        "call errors and diagnostics",
        "e4340dd6f4cb0d4f7517918232abd5e96569dace363f55a4c5e6e554b1d2d6a2",
    ),
    (
        "src/lib.rs",
        "module and type resolution",
        "f6c56111d20515e8b2f3c1605cc2875f1be3fea8a987619dbf08924f7f9d85ab",
    ),
    (
        ENTRY,
        "inputs, requests, scripted failures, judgments, report, stdout and termination",
        "7dd71a590906edcee15467124e48612eb230de03a8e833a2933e7df26ca925f3",
    ),
    (
        "src/protocol.rs",
        "exit constants",
        "16d4ff6718dd6d12ba38d20e30f43bab7ee05dc30402eb6d62da6f096f493815",
    ),
    (
        "src/repair.rs",
        "attempts, calls, checks, repairs and failure returns",
        "d6bd4bd587fbfb0ddb3c1e8eeb772aa5cd6e949ed910892a46752834325a63fe",
    ),
    (
        "src/request.rs",
        "request serialization, replies and billing fields",
        "ba636674db090bfefb9a9667a9f211a4631f60c02346055e29fc8dd7afe2ed38",
    ),
    (
        "src/taskset.rs",
        "task identifiers and request bindings",
        "9c7084a611ba9bd05d0dd2c17759f965e714c838146c0f9fdb21b4937954306c",
    ),
    (
        "Cargo.toml",
        "crate, edition and dependencies",
        "03bd3c88e381424fc6058c236ed5a0a5b1ea4c1386df97941a4cb59b0fa744e5",
    ),
    (
        "Cargo.lock",
        "dependency resolution",
        "ab997739543a000a0f3eb5f67d5a217c6df64c7b5a84d7428087d60ad949b0d9",
    ),
    (
        PROJECTION,
        "input domain, event order and independent presentation",
        "356d2721857a4b5b4f3e0a251d6d1e216f15d7238cb0c0c01491d214aeda74ce",
    ),
];

const CONTEXT: [Pin; 3] = [
    (
        MEASURE,
        "threshold constants, counts, verdict words and exit",
        "cadeeb32f95ea03b9c49750feae21ecf780585d84f3c0b0ea6cada635413bfca",
    ),
    (
        MEASURE,
        "initial counts, loop bounds and empty set guard",
        "beebe500d62b4682a4152b6b59948e6357c1786d1af812e4335a1aa17b7587d1",
    ),
    (
        MEASURE,
        "break, task dispatch, billing, outcome writes, final counts, text and JSON",
        "1f0a9cbdc0f48e77e6a51766d1ff42c07b5351dc14307d0275c6e5873a84a81d",
    ),
];

fn uncovered(path: &str, reason: impl std::fmt::Display) -> String {
    format!(
        "{path}: uncovered effect ({reason}), affected observations: {}",
        OBSERVATIONS.join(", ")
    )
}

fn invariant(
    (path, operations, expected): Pin,
    src: &[u8],
    bytes: Range<usize>,
) -> Result<Region, String> {
    let sha256 = sha256_hex(&src[bytes.clone()]);
    if sha256 != expected {
        let line = |end| src[..end].iter().filter(|&&b| b == b'\n').count() + 1;
        let (first, last) = (line(bytes.start), line(bytes.end.saturating_sub(1)));
        return Err(uncovered(
            &format!("{path}:{first}-{last}"),
            format!("changed region: {operations}"),
        ));
    }
    Ok(Region {
        path,
        bytes,
        operations,
        sha256,
    })
}

fn read(root: &Path, path: &str) -> Result<Vec<u8>, String> {
    let file = root.join(path);
    let fail = |e| uncovered(path, e);
    if !file.symlink_metadata().map_err(fail)?.is_file() {
        return Err(uncovered(path, "expected regular file"));
    }
    fs::read(file).map_err(fail)
}

// Only the reviewed crate and projection enter the isolated build. Tests may
// change separately. Cargo auto-discovery (build.rs, .cargo, src/bin etc.)
// must never silently expand the checked input set.
fn inventory(root: &Path, dir: &str, allowed: &[&str]) -> Result<(), String> {
    let child = root.join(dir.trim_end_matches('/'));
    let folder = if dir.is_empty() { root } else { &child };
    let fail = |e| uncovered(dir, e);
    if !folder.symlink_metadata().map_err(fail)?.is_dir() {
        return Err(uncovered(dir, "expected directory"));
    }
    for entry in fs::read_dir(folder).map_err(fail)? {
        let name = entry.map_err(fail)?.file_name();
        let name = name
            .to_str()
            .ok_or_else(|| uncovered(dir, "invalid path"))?;
        let path = format!("{dir}{name}");
        if !allowed.contains(&path.as_str()) {
            return Err(uncovered(&path, "unreviewed build or source input"));
        }
    }
    Ok(())
}

fn fixed_inputs(root: &Path) -> Result<Vec<Region>, String> {
    inventory(
        root,
        "",
        &[
            ".git",
            ".gitignore",
            ".kiro",
            "Cargo.toml",
            "Cargo.lock",
            "tests",
            "src",
            "review",
        ],
    )?;
    inventory(root, "src/", &SOURCES)?;
    inventory(root, "review/", &[PROJECTION])?;
    FIXED
        .into_iter()
        .map(|pin| {
            let data = read(root, pin.0)?;
            invariant(pin, &data, 0..data.len())
        })
        .collect()
}

/// Bind the reviewed observer, manifests and surrounding modules for concrete
/// execution. The decision file can still run when its syntax cannot be modeled.
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
pub(crate) fn build_inputs(
    root: &Path,
) -> Result<std::collections::BTreeMap<&'static str, String>, String> {
    let decision = sha256_hex(&read(root, MEASURE)?);
    Ok(fixed_inputs(root)?
        .into_iter()
        .map(|r| (r.path, r.sha256))
        .chain([(MEASURE, decision)])
        .collect())
}

pub fn validate(
    root: &Path,
    observer: &str,
    observer_source: &str,
    projection: &str,
) -> Result<Coverage, String> {
    if (observer, observer_source, projection) != (VERSION, ENTRY, PROJECTION) {
        return Err(uncovered(
            &format!("{observer} {observer_source} {projection}"),
            "unknown observer contract",
        ));
    }
    validate_decisions(root, None)
}

/// Bind exactly the bytes passed to the interpreter to the executable.
#[cfg(all(target_os = "linux", target_arch = "x86_64"))]
pub(crate) fn snapshot(
    root: &Path,
    inputs: &std::collections::BTreeMap<&'static str, String>,
) -> Result<Coverage, String> {
    let expected = inputs
        .get(MEASURE)
        .ok_or_else(|| uncovered(MEASURE, "missing build hash"))?;
    validate_decisions(root, Some(expected))
}

fn validate_decisions(root: &Path, expected: Option<&str>) -> Result<Coverage, String> {
    let mut invariants = fixed_inputs(root)?;
    let src = read(root, MEASURE)?;
    if expected.is_some_and(|digest| digest != sha256_hex(&src)) {
        return Err(uncovered(MEASURE, "observer source changed since build"));
    }
    let source = std::str::from_utf8(&src).map_err(|e| uncovered(MEASURE, e))?;
    let model = derive(source)
        .map_err(|e| uncovered(&format!("{MEASURE}:{}:{}", e.line, e.column), e.reason))?;
    let [functions, stop] = model.ranges();
    let fixed = [
        0..functions.start,
        functions.end..stop.start,
        stop.end..src.len(),
    ];
    for (pin, range) in CONTEXT.into_iter().zip(fixed) {
        invariants.push(invariant(pin, &src, range)?);
    }
    let modeled = [
        (functions, "comparison helpers and verdict"),
        (stop, "early stop predicate"),
    ]
    .into_iter()
    .map(|(bytes, operations)| Region {
        path: MEASURE,
        sha256: sha256_hex(&src[bytes.clone()]),
        bytes,
        operations,
    })
    .collect();
    Ok(Coverage {
        model,
        observer: VERSION,
        observations: OBSERVATIONS,
        modeled,
        invariants,
    })
}
