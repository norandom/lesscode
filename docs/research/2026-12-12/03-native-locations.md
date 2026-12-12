# R220 · Rust locates 22 calls and resolves 16 with a declared source root

- Written 2026-12-12 at 17:40 Europe/Berlin. Execution from 16:36:22 UTC
  (build setup) through 16:39:19 UTC (comparison) on the same day.
- Completed exploratory RD4 and RD5 following [R219](02-located-discovery.md).
  [Frozen checks](../../../.kiro/specs/responsibility-discovery/rd4-gate.md)
  address draft requirements 2 and 3. Known cases, no held-out sample.

## Decision and falsification

**Revise.** Exposing existing results alone cannot identify every target.
Rust has enough syntax information to place each known call in its enclosing
function. A research example joined those locations to the existing resolver.
Six positive sites still lacked targets after correcting the source root.
A single such gap rejects a display-only solution.

| Known calls | Correct owner and line | Bound with repository paths | Bound with src as import root |
|---|---:|---:|---:|
| Click | 14/14 | 9 | 9 |
| ItsDangerous | 5/5 | 3 | 5 |
| Werkzeug | 3/3 | 1 | 2 |

## Evidence

- [RD4 rows](rd112/sites.jsonl) match every R219 positive by file, call
  line, qualified enclosing name and definition line. The replay matched
  byte for byte. Each row gives repository, path, call or field line,
  spelling, class, function, function start and target byte ID or status.
- [RD5 rows](rd112/roots.jsonl) recover ItsDangerous test_encoding.py
  lines 21 and 27 and Werkzeug tests/sansio/test_utils.py line 37. Absolute
  imports start at the supplied root in native/src/metrics.rs import_paths.
  Only the descriptors changed. The new paths were unique and all existing
  positive targets survived. Target offsets 12589, 548 and 1224 were checked
  against the respective function declarations.
- Five click.format_filename calls through the public package and
  _sansio_utils.get_host at wsgi.py:106 remain unresolved. All ten other
  Werkzeug spellings stayed unresolved. They still require review.
  Separately, a synthetic direct import resolved to helper.py:0 while
  parameter shadowing and duplicate imports both remained unresolved.
- The example supplied self.ui_filename by hand and classified the left
  side at 273 and a possible reader at 278. It did not infer the field,
  establish object identity, or verify data flow. The standard CLI does
  not produce this joined view.

## Frozen inputs and replay

Use the [R219 checkouts and Git manifests](02-located-discovery.md#frozen-inputs-and-method)
under /lab. All 143 paths and the clean checkout revisions were checked.
The Rust example reads the manifests as input, without independently
validating their blob hashes. No specimen code was run. Use the native
tree and .kiro/vocabulary.toml at 5b64477. No dependency changes.
Cargo.lock SHA-256 632491fef29811436db14b6b421bbaa1dbe2524f61eb1b415a146c3144201b5e.
Docker cargo-zigbuild image ID 3abe26afb5537ea225c223c6790c1bf056271ef51ea52d2c4e343c569c8f129a,
mounted Rust 1.100.0 on Linux x86_64. This differs from the 1.98.1 pin.
No cross-platform or release validation.

Use a disposable copy of native with the sibling .kiro directory.
Mount [rd112](rd112) as /probe. The initial library build lacked the
compile-time vocabulary file. Restoring it in the copy fixed the build.
With the locked crates cached, run from that copy.

```sh
export CARGO_TARGET_DIR=/work/target CARGO_PROFILE_DEV_DEBUG=0 CARGO_INCREMENTAL=0
cp /probe/rd112.rs examples/rd112.rs
patch -o examples/roots.rs examples/rd112.rs < /probe/roots.patch
for example in rd112 roots; do
    cargo build --locked --offline --example "$example" -j 6
    timeout 120 "/work/target/debug/examples/$example"
done
```

[Example](rd112/rd112.rs) uses functions_of, parse_clean, walk, ancestors
and measure_call_layers with full-file spans and all files together per
repository. [RD5 patch](rd112/roots.patch) removes one src/ prefix and
checks collisions. The [comparison](rd112/check.jq) originally used jq
index on an array key, which matched no rows. Explicit tuple equality fixed
the evaluator without changing the saved results. From rd112 run

```sh
for f in sites.jsonl roots.jsonl; do
    jq -es --slurpfile prior ../rd111/results.json --slurpfile linked ../rd111/linked.jsonl -f check.jq "$f"
done
```

## Interpretation

The examples start from supplied spellings. Aliases that rename a function,
indirect dispatch and nested scopes outside these cases remain untested.
The data justify testing a small binding rule for module attributes with
explicit import evidence. No new parser is indicated by these results.
No replacement, behavioral rerun, compression or adoption was attempted.
See the [spec boundary](../../../.kiro/specs/responsibility-discovery/research.md#native-boundary).
