//! The operator supplies a full Git object ID outside the submitted project.
//! Never obtain this setting from a declaration, its command environment or a receipt.
use super::context::Context;
use super::declaration::{Review, POLICY};
use super::revisions::{blob, is_ancestor, resolve};

const PIN: &str = "LESSCODE_REVIEW_REVISION";

pub(super) fn required() -> bool {
    std::env::var_os(PIN).is_some()
}

pub(super) fn verify(c: &Context, review: Option<&Review>) -> Result<(), String> {
    let concrete = review.is_some_and(|r| r.schema == 2);
    let Some(value) = std::env::var_os(PIN) else {
        if concrete || introduced(c)? {
            return Err(format!(
                "independent review required: set {PIN} and recheck"
            ));
        }
        return Ok(());
    };
    let pin = value.to_str().ok_or("invalid review revision")?;
    if !matches!(pin.len(), 40 | 64) || !pin.bytes().all(|b| b.is_ascii_hexdigit()) {
        return Err(format!("{PIN} requires a full commit ID"));
    }
    if pin != c.revisions.base || pin != c.declaration.base || resolve(&c.repo, pin)? != pin {
        return Err("candidate base differs from independent review".into());
    }
    if !concrete || c.base_tree.get(POLICY) != c.step_tree.get(POLICY) {
        return Err("missing or changed observation policy".into());
    }
    if !is_ancestor(&c.repo, pin, &c.revisions.step)? {
        return Err("candidate outside reviewed history".into());
    }
    Ok(())
}

// The selected branch cannot drop its observation contract by naming an earlier base.
fn introduced(c: &Context) -> Result<bool, String> {
    let Some(id) = c.step_tree.get(POLICY) else {
        return Ok(false);
    };
    if Some(id) == c.base_tree.get(POLICY) {
        return Ok(false);
    }
    let rows: Vec<serde_json::Value> =
        serde_json::from_slice(&blob(&c.repo, id)?).map_err(|e| format!("{POLICY}: {e}"))?;
    Ok(rows
        .iter()
        .any(|row| row["branch"] == c.declaration.branch && row["schema"] == 2))
}
