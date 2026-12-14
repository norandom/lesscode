# SG22 stream comparison panel freeze

Use the exported Rust stream monitor and its five integration tests from
740311d9f26c6e95921c6c1da80b302cf5d0e653. Compare the entire ordered
serialized divergence list, including messages, between clean and each
compiled edit. Only callers found in the repository were the integration
tests. Selection is based on the separate public contract, two input streams
and cross-event aggregation. Dashboard rendering would additionally require
a page-level oracle. Syntax metrics would require a grammar-specific corpus.

The source edits in panel.py are frozen before calibration. Training changes
the treatment of candidate-only sinks. Four held-out edits affect byte
accounting, repeated commutative lines, repeated sink names in the order
comparison, and ordering of multiple findings. The equivalent control uses
stable sorting for candidate lines. All variants must pass the ordinary
suite. Each held-out edit must differ from clean on a designated witness,
and each must have a different signature across the full calibration corpus.
Any failing criterion ends qualification for this panel version.

Use fresh comparisons with sinks x, y and commutative z, input-order sequence
numbers and payloads empty, a, aa, a followed by newline, and é. Freeze four
directed qualification cases followed by 20 independent calibration batches,
64 random pairs per batch. For each side choose length uniformly from 0..3
and sample sink and payload independently with replacement. Seed Python's
Random with 16200 through 16219. Keep directed cases outside the random
scores. Qualification requires the equivalent control to agree throughout,
and the median random batch to detect fewer than four held-out edits.
This diagnoses room above the calibration baseline. The guided hybrid may
still saturate. Do not select or replace edits after scoring.

For the next paired trial retain the guided hybrid as control, the same
two starts (empty/empty and one identical x/a event per side) and 64 charged
executions per arm including training replays. Use 20 fresh paired seeds
16300..16319 and the previous ten-percentage-point improvement criterion
with positive paired bootstrap lower bound. Keep calibration cases, labels
and scores outside the generator. Seal streams before offline scoring.
