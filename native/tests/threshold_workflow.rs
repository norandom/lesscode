//! Qualification checks for the bounded Rust workflow.
use lesscode_core::budgets::{check, BudgetsConfig, FileReport};
use serde_json::Value;
use std::path::Path;

#[test]
fn sg56_checks_registered_sources_against_both_sets_of_limits() {
    let inventory: Value =
        serde_json::from_str(include_str!("../../.kiro/complexity-budgets.json")).unwrap();
    let scope = inventory["repositories"][0]["owners"]
        .as_array()
        .unwrap()
        .iter()
        .find(|row| row["spec"] == "solver-guided-reduction")
        .expect("missing SG56 inventory");
    let paths = scope["include"].as_array().unwrap();
    let budgets: BudgetsConfig =
        serde_json::from_str(include_str!("../complexity-budgets.json")).unwrap();
    let root = Path::new(env!("CARGO_MANIFEST_DIR")).join("src");
    let (reports, unlisted, code) = check(&root, &budgets).unwrap();
    assert_eq!(
        code, 0,
        "native budget check failed, unlisted: {unlisted:?}"
    );
    assert!(!paths.is_empty());
    for selected in paths {
        let path = selected
            .as_str()
            .unwrap()
            .strip_prefix("native/src/")
            .unwrap();
        assert!(
            within_scope(&reports, path),
            "missing or over budget: {path}"
        );
    }
}

#[test]
fn sg56_rejects_missing_or_oversized_inputs() {
    let mut file = FileReport {
        path: "reviewed.rs".into(),
        present: true,
        total_lines: 400,
        logical_units: 300,
        longest_fn_lines: 80,
        limit: [2800, 300, 560],
        ..FileReport::default()
    };
    let valid = |f: &FileReport| within_scope(std::slice::from_ref(f), "reviewed.rs");
    assert!(valid(&file));
    assert!(!within_scope(&[], "reviewed.rs"));
    file.total_lines += 1;
    assert!(!valid(&file));
    file.total_lines -= 1;
    file.longest_fn_lines += 1;
    assert!(!valid(&file));
    file.longest_fn_lines -= 1;
    file.logical_units += 1;
    assert!(!valid(&file));
}

fn within_scope(reports: &[FileReport], path: &str) -> bool {
    reports.iter().any(|r| {
        r.path == path
            && r.present
            && !r.exceeded()
            && r.total_lines <= 400
            && r.logical_units <= 300
            && r.longest_fn_lines <= 80
    })
}

#[cfg(target_os = "linux")]
#[path = "step_support/threshold.rs"]
mod threshold;

// The frozen projection expects this type at the crate root. Only the test
// binary links it. The oracle below does not depend on either implementation.
#[cfg(target_os = "linux")]
use threshold::oracle as lower;

#[cfg(target_os = "linux")]
mod domain {
    include!("../../docs/research/2026-12-15/sg56/domain.rs");
}

#[cfg(target_os = "linux")]
mod step_support;
#[cfg(target_os = "linux")]
#[path = "step_support/threshold_plan.rs"]
mod threshold_plan;
