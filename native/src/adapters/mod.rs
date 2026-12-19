//! Multi-language runtime adapters module.
//!
//! Governed by:
//! - `docs/architecture/multi-language-deconvolution.md`
//! - `.kiro/specs/typescript-deconvolution-adapter/design.md`
//! - `.kiro/specs/java-deconvolution-unification/design.md`

pub(crate) mod binding;
pub mod capabilities;
pub mod driver;
pub mod effects;
pub(crate) mod import_trace;
pub mod java;
pub(crate) mod ordered;
pub mod rust;
pub mod typescript;

pub(crate) use rust::trial_thresholds;
