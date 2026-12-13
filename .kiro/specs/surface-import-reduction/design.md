# Share import name decoding

Design for review against the [approved requirements](requirements.md).
The source and tests at `afbe7f9` match the protected revision `86986dd`.

## Proposed change

In [scan_imports](../../../native/src/surface.rs#L321), replace the plain import
child loop and its match with the following loop. Update the documentation of
[imported_names](../../../native/src/surface.rs#L237) to describe both import forms.

```rust
for (candidate, local) in imported_names(node) {
    if modules.contains(&candidate) {
        events.push(ScanEvent::ModuleMarker(candidate.clone()));
        upsert(&mut alias, local, candidate);
    }
}
```

The locked tree-sitter-python 0.25.0 grammar allows dotted names and aliased
imports in both forms. Only a from-import has a source module to skip or a
wildcard child to report. The helper already visits named children in order,
uses the full dotted name as the default local key and skips incomplete alias
pairs. A recovered syntax tree can violate assumptions about valid input.
The comparison below covers that risk.

The helper collects a vector before filtering. The old loop processed one
pair at a time. This adds temporary storage proportional to the names in one
statement, including out-of-scope names. Keep the helper interface unchanged
to avoid changing re-export handling in `top_level_kinds`. A change to the
iterator or parser would need separate review.

## Observable behavior

[derive_surface](../../../native/src/surface.rs#L652) consumes import events
before calling `scan_uses` with the final alias map. Preserve breadth-first
traversal, module filtering, insertion order and last-binding updates.
Leave `module_text`, relative resolution, patch handling, serialization and
the extractor version unchanged. No new dependencies or runtime execution
of Python inputs are needed.

## Comparison

Build the baseline and candidate separately. Run both binaries against the
same absolute fixture directory with identical arguments because the report
includes the root. Compare exit status and raw stdout and stderr byte for byte.
Keep the order of object keys and arrays. Check that the baseline reports
the expected sentinel uses so that empty results cannot pass by accident.

| Fixture | Observation |
| --- | --- |
| Unused dotted import and nested alias | Module markers, importer paths and attribute tags |
| Two scoped modules with an unrelated import between them in one statement | Both markers in baseline order, no unrelated entry |
| Reused alias followed by a read and a patch | The final binding owns both uses |
| Symbol, submodule, future, wildcard and re-export cases | Original names, tags and kinds |
| Relative import with package and parent roots | Compare each root to its own baseline as described in [R218](../../../docs/research/2026-12-12/01-responsibility-discovery.md) |
| Missing alias or malformed list followed by a valid import and read | Compare recovered findings with `surface derive` and diagnostics with `surface check-syntax` on the importer |
| Long mixed list with repeated aliases | Retained order and binding behavior under the additional allocation |

Use a direct Rust assertion for event order if the public report combines
events. Keep all existing tests. Run the surface and regenerator suites with
cargo-nextest on each revision after building the scripted_model example.

## Decision criteria

Use one Rust scope for both measurement and planning under `native/src` with
`surface.rs`, `main.rs`, `lib.rs`, `jsonval.rs`, `receipt.rs` and `regenerator.rs`.
Keep `native/tests/` separate. Focus on `scan_imports` and include the shared
decoder and its callers in review. Python is parsed fixture data here.
The Rust call graph alone cannot establish report compatibility.

Refresh the plan against the actual committed base. Compare production lines,
statements, decisions and tokens across the whole change, including any new
helpers. Report tests separately. Require a net reduction, no token growth,
unchanged observations and no loss of fault detection. Account separately
for the four [previous timeouts](../../task_135_handover.md).
Record the verdict and require both `step check` and `step guard` to exit zero.
A mismatch or incomplete check leaves the candidate unaccepted. Adoption
requires owner review.
