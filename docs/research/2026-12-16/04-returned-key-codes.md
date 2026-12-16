# R293 · A missing test for 31 keyboard code results

**Keep the rule for another experiment.** The Rust library `keyboard-types`
maps a logical key to a legacy numeric code. When I changed the code
for Enter from 13 to 14, the original suite passed. The same thing
happened at all 31 integer returns in this method. A new regression
test caught every change and passed on the original code.

Written 2026-12-16 at 15:33 UTC. The preregistered experiment ran
15:29:21–15:32:18 UTC that day. Reviewed inline.
[Protocol](sg59/protocol.md) · [Prototype decision](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg59--returned-key-codes--2026-12-16)
· [Source mutation criteria](../../../.kiro/specs/solver-guided-reduction/acceptance.md#what-each-result-means)
· [Predecessor R292](03-terminal-colour-faults.md).

## What the tests missed

[R292](03-terminal-colour-faults.md) found two errors in terminal colour
selection that ordinary planning missed. On a different library, I
tested whether changing a literal returned by a match arm could expose
a missing assertion. One useful case required an edit absent from the
ordinary plan, a passing original suite, a changed public observation
and a failing replay with a new test. Zero such cases would reject the
hypothesis for this method.

| Source change | Generated | Passed original suite | Changed observed result | Detected by added test |
| --- | ---: | ---: | ---: | ---: |
| Ordinary plan, helper error message | 1 | 1 | 0 | Unscored |
| Increment one returned integer | 31 | 31 | 31 | 31 |

The ordinary planner selected six sites, five without an operator.
It printed `no fault planted` for `Key::legacy_keycode`. Its one change
emptied the message in `first_char` if a string has no first character.
The method calls that helper only for a one-byte string. That guard
explains why the message change survived without changing any of the
438 results. I reconstructed the file, verified the planner's digest
and ran it again.

The [source rule](sg59/cases.py) changed each standalone decimal match
result by one, including nested arms. It used the reviewed line range,
a frozen file hash and a text pattern. No search used test feedback.
The 31 generated files were distinct. Every one compiled, passed two
nextest tests and four doctests and produced a distinct output vector.
No generated change was invalid, unjudged or unchanged on this panel.

| Returns changed individually | Sites | Distinct inputs with a changed result |
| --- | ---: | ---: |
| Named keys such as Enter | 17 | 17 |
| Space | 1 | 1 |
| Punctuation pairs | 11 | 22 |
| Other one-byte characters | 1 | 43 |
| Other named keys and strings outside the one-byte case | 1 | 293 |
| Total | 31 | 376 |

The 376 inputs form disjoint sets across the 31 changes. The remaining
62 are ASCII letters and digits, whose results come from expressions.
Changing one fallback affected 293 inputs but counts as one fault.
The [witness table](sg59/witnesses.tsv) gives each line, affected input
count, first differing key and before and after values.

## Protection and cost

Before running the integer changes I froze an external Rust caller that
constructs every named variant (307), all 128 ASCII characters and
the strings `""`, `"ab"` and `"é"`. It reads the public method directly.
Two clean runs had identical outputs. Changing the first return from
`8` to `8_u32` preserved them. The separate `4294967296` control
failed compilation as out of range for u32. Neither control scored.

The [trial](sg59/trial.py) took the first differing input in the fixed
order for each survivor and recorded the clean result. The resulting
single test cost 37 lines plus four lines of Cargo registration because
the packaged manifest disables automatic test discovery. On every
faulty replay both original tests passed and the new test failed at
the matching assertion with the expected pair of numbers. All three
tests and four doctests passed before and after that replay on clean
code. Doctests ran on every original-suite variant. The failing
protected replays used nextest alone.

Both rules had a ceiling of 31 changes. The new rule consumed the
full allowance versus one native change. Its 31 initial suites, 31
public observations and 31 protected replays are extra work. This
trial establishes feasibility on one mapping. It gives no estimate of
advantage per execution. The baseline supplies the expected values,
so these checks protect compatibility with that revision. They cannot
establish conformance to a browser standard.

## Scope and reproducibility

The local Cargo archive of keyboard-types 0.8.3 identifies upstream
revision `24446d6fe974bca4303affd07072939f4a7aab6f`. The library is
available under MIT or Apache-2.0. One manifest declares a single
library and no build script. Its root exports Key and NamedKey.
KeyboardEvent stores a Key. No internal caller invokes this conversion.
The public caller supplies the observation boundary. All eleven Rust
modules, including generated name tables and optional WebDriver code,
were in the [plan](sg59/plan.json). Mutation focused on the conversion
and its first-character helper. The Python generator and documentation
assets supply no runtime conversion. The original source and tests
were untouched outside the disposable experiment.

Lesscode ran from local main `ff2b9c4` with 42 unrelated paths excluded.
Linux x64 used rust:1.98.1-bookworm, nextest 0.9.143, all features and
offline locked dependencies. The 2.5.1 evaluator matched R292 by
digest. Its build revision remains unknown. Python 3.11.2 ran research
scripts only. No model, seed, solver or upstream edit was involved.
The trial stayed within its 20-minute and 4 GiB bounds.

### Replay the receipts

Use a fresh directory with [the SG59 files](sg59) in a Linux container.
The [archive](sg59/receipts.tar.xz) SHA-256 is
`616d6fd7fd7187adcfabc79b129272d25271687e1cea5e0e627769e13bdb7eb7`.
It includes the three sources needed for the audit, licences, manifest,
lock, tool versions, plans, raw observations, test logs and generated
test. The [audit](sg59/audit.py) checks the observed results after the
trial. It reproduced the table and rejected a substituted failure log.

```bash
set -e
tar -xJf receipts.tar.xz
sha256sum --quiet -c SHA256SUMS
sha256sum --quiet -c support.sha256
python3 -B audit.py > verified.tsv
cmp witnesses.tsv verified.tsv
```

### Run from source

Use a separate, empty /trial. Supply the original crate archive from
the Cargo cache and the pinned binaries as `bin/core` and
`bin/cargo-nextest` on PATH. Copy protocol.md, plan.json, cases.py,
trial.py and audit.py into /trial. Verify the inputs against
`out/frozen.sha256` and `out/scripts.sha256` from the receipt audit.
Fetch locked dependencies for x86_64-unknown-linux-gnu before disabling
networking. The archive's partial tree is for auditing only.

```bash
set -e
mkdir keys out
tar -xzf keyboard-types-0.8.3.crate --strip-components=1 -C keys
(cd keys && cargo fetch --locked --target x86_64-unknown-linux-gnu)
# Disconnect networking before the following commands.
export CARGO_NET_OFFLINE=true
timeout 600 core step plan --config plan.json --work work --out out/plan.json
cp work/plan-run.json out/run.json
python3 -B trial.py
python3 -B audit.py
```

## Next decision

**Revise before production.** This library was selected after reading
its source and tests. The result is exploratory, with no blinded score.
The two disclosed colour faults from R292 were excluded. The tool
still needs evidence on code with existing assertions and a cost
limit smaller than the site count. A useful next trial would compare
equal numbers of changes on a fresh mapping and count distinct public
differences that survive existing tests. No production operator,
automatic test generation feature or reduction is approved here.
