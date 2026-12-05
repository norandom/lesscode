//! The model seam of lesscode: the only place that talks to a model service.
//! Spec: `.kiro/specs/model-seam/`.

pub mod check;
pub mod client;
pub mod endpoint;
pub mod error;
pub mod guard;
pub mod guard_report;
pub mod guard_run;
pub mod measure;
pub mod notice;
pub mod protocol;
pub mod record;
pub mod reference;
pub mod repair;
pub mod request;
pub mod structure;
pub mod taskset;
pub mod wait;

pub use client::{Attempt, begin, host_of, send};
pub use endpoint::endpoint_from;
pub use error::CallError;
pub use notice::{Notice, Terminal};
pub use request::{CallRequest, Reply, Sent, Stop, Wait};
pub use wait::{Clock, Limits, Time, WaitPolicy, call, call_with};
