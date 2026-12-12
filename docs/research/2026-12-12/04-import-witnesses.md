# R221 · Rust traces the six open calls, but competing definitions can mislead it

- Written 2026-12-12 at 17:44 Europe/Berlin. Probe execution 16:42:42–16:43:50 UTC on the same day.
- Completed exploratory RD6 and RD7 following [R220](03-native-locations.md).
  [Frozen checks and dated revisions](../../../.kiro/specs/responsibility-discovery/rd6-gate.md)
  address draft requirements 2 and 3. All real sites were chosen by inspection.

## Decision and falsification

Keep import paths as review evidence. A disposable Rust example found
the six desired links without changing the shipped resolver. **RD6 failed
three subsequent controls.** RD7 withheld all three false links and one
additional competing class while retaining the real results. An incorrect
target or lost required link would have rejected the narrower rule.

## Real cases

The [input](rd112/roots.jsonl) is RD5's saved list of sites. The example
rechecked each unresolved call in the source tree. It followed the written
import and at most one explicit package export. It received no target file
or expected definition line. [Output](rd113/links.jsonl) records source,
line, spelling and the evidence or null. Paths use RD5 import roots.

| Call sites | Import evidence | Outcome |
|---|---|---|
| Click tests/test_utils.py:104–108 | Imports at 9 and 10 bind click. __init__.py:69 exports format_filename. | Five links to click/utils.py:404 |
| Werkzeug wsgi.py:106 | Line 10 names utils as _sansio_utils. | One link to werkzeug/sansio/utils.py:49 |
| Werkzeug tests/test_wsgi.py:62, 67, 70, 73, 223, 233 | Line 10 imports wsgi. | Six links to the distinct wrapper werkzeug/wsgi.py:86 |
| Other Werkzeug spellings | Two bare calls and two self calls | Four remain unresolved |
| Extra Click test_utils.py:16 | Same imports, export 68 | One link to click/utils.py:219 |

The first two rows cover the six positive misses among the 22 R220 sites.
The previous 16 matches were carried forward without reanalysis. ItsDangerous
had no unresolved input. The six wrapper calls and four unresolved spellings
are the ten adverse real sites. The extra call is separate. This does not
measure recall over a repository or establish complete responsibilities.

## Error analysis and revision

The first synthetic set admitted a package alias and rejected nine cases
involving shadows, assignments, competing imports, wildcards, a replaced
or missing export, module/package collision, a patched attribute and
duplicate mapped paths. [Additional controls](rd113/adverse.rs) then
exposed [three false suggestions](rd113/adverse.jsonl). Each pointed to
pkg/utils.py even though a local import replaced the alias, a later
function replaced the export or the parent package already bound the name.

The [RD7 guard](rd113/guard.rs) rejects competing declarations or local
imports and checks the immediate parent package for the child name.
[All four diagnostic cases](rd113/guarded.jsonl) now return null.
Both versions replayed byte for byte on the main output. These checks are
deliberately broad and may reject unrelated scopes. They do not model
all assignment forms, conditional imports, dynamic attributes, transitive
re-exports, import order or runtime patching. The probe only tries
two-part spellings with a unique matching call on the supplied line.

## Replay

Reuse the [R220 build setup, pins and manifests](03-native-locations.md#frozen-inputs-and-replay)
with the unchanged native library at e2b95db. The three clean Git manifests
matched HEAD. Use the same Linux container and Rust 1.100.0, with a writable
copy of native at /work/core, the vocabulary file beside it and the
2026-12-12 research directory mounted read-only at /research. Configure
CARGO_TARGET_DIR=/work/target. No new dependencies or specimen execution.
[RD6 example](rd113/imports.rs) SHA-256
d52a78dcd7d45ffd7f17f2381c0da68a9345ac5e3d43eb6c29323c3427488d2c.
After cargo build --locked --lib, run from /work/core.

```sh
p=/research/rd113
cp "$p/imports.rs" examples/rd113.rs
cp "$p/adverse.rs" examples/adverse.rs
cargo build --locked --offline --example rd113 --example adverse
timeout 120 /work/target/debug/examples/rd113 > /work/links.jsonl
timeout 120 /work/target/debug/examples/adverse > /work/adverse.jsonl
sh "$p/variant.sh" > /work/guarded-controls.jsonl
cmp /work/links.jsonl "$p/links.jsonl"
cmp /work/adverse.jsonl "$p/adverse.jsonl"
cmp /work/guarded-controls.jsonl "$p/guarded.jsonl"
```

[Variant script](rd113/variant.sh) reproduces the changed example and
compares its main output. Rust warns that the included example entry point
and original controls are unused in the diagnostic binaries. From rd113
on the host, verify the [expectations](rd113/check.jq) with

```sh
jq -es --slurpfile prior ../rd112/roots.jsonl -f check.jq links.jsonl
jq -es 'length==4 and all(.[]; .[1]==null)' guarded.jsonl
```

## Next decision

[Review boundary](../../../.kiro/specs/responsibility-discovery/research.md#import-evidence)
remains provisional. Evaluate a fresh responsibility without supplying
known call lines before claiming discovery. No production changes,
behavioral reruns, measured reduction, adoption or implementation approval.
