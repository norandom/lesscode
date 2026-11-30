//! The dashboard: everything that shows a run or a set of runs, and nothing else.
//!
//! Governed by `.kiro/specs/run-dashboard/design.md` and `.kiro/specs/report-set/design.md`
//! ("The border between core and dashboard"). Core measures, plants faults, runs and judges; it
//! holds no page text and no drawing. The commands under `step` decide what to show and call into
//! this module; nothing here names `step`. Of core, only the batch runner and the command runner
//! name this module: they tell the watch what happens in a run. `tests/dashboard_border.rs` keeps
//! these rules. The page itself is the text under `native/page/`.

pub mod list;
pub mod log;
pub mod names;
pub mod open;
pub mod pdf;
pub mod report;
pub mod serve;
pub mod set;
pub mod set_build;
pub mod set_map;
pub mod set_names;
pub mod set_read;
pub mod snapshot;
pub mod subject;
pub mod text;
pub mod vocabulary;
pub mod watch;
