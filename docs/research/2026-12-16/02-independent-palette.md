# R291 · One Rust palette removed 532 production tokens

> **Terminology update, 2026-12-16.** This trial tested the Rust library
> `colored`. Its “RGB fallback” selects the nearest of 16 terminal colours
> when the library does not detect full colour support. The original source
> size figures below count [syntax tree leaves](../../ontology.md#source-size-and-ai-usage).

**Accept the isolated reduction.** Pairing the foreground and background
codes and searching one ordered RGB palette removed 38.78% of the rendering
code and 6.94% of the library's production tokens. The ordinary step passed
through committed guard. The original tests missed two public errors.
Keep the independent regression test with the candidate.

Written 2026-12-16 at 11:24 CET. Setup began at 11:13. The preregistered
trial ran from 11:15:01 to 11:22:23 CET, followed by archive verification.
[SG57 protocol](sg57/protocol.md) · [§8 decision](../../../.kiro/specs/solver-guided-reduction/acceptance.md#reduction-decision)
· [prototype gate](../../../.kiro/specs/solver-guided-reduction/prototype-gate.md#sg57--independent-rust-palette--2026-12-16)
· [R290](01-installed-thresholds.md). Review was inline.

## Hypothesis and boundary

After R290's 22-token result, test the removable implementation on
independent code. In [colored 3.1.1](https://crates.io/crates/colored/3.1.1)
two matches assigned terminal codes to the same colors. A vector named
the palette again, a separate match converted each entry to RGB and a
pipeline picked the closest color. Reject the replacement on a changed
observation, weaker fault detection, missing required check, fewer than
400 tokens saved or growth in nodes or lines.

The crate archive identifies source revision
`5204a26619e10fda0adc77f07588811d6102a40d`. Its source and modified
color.rs in the [receipts](sg57/receipts.tar.xz) are available under
MPL-2.0. See LICENSE in the archive and the trial repository. All Git
IDs below belong to that disposable repository. Lesscode started at
`57f3ca6`. The 42 unrelated paths stayed outside the run.

The package has one library and no build script. Its six linked modules
include both public conversion methods, control, style, custom colors,
error rendering and the Display caller. The caller emits background
before foreground and repeats the style after nested resets. The seventh
source, formatters.rs, has no module declaration or caller. Six examples,
integration tests and snapshots are consumers or checks. Windows console
support, the no-color feature and external applications remain untested.

The edit retains exhaustive matching, both public methods and their
borrowed or owned strings. One private selector pairs named codes and
chooses the extended prefix. The fallback uses unsigned differences
widened before squaring. Three squares total at most 195,075. The
nonempty constant has the original order, so the first minimum still
wins. The new selector adds a call. Fallback enters it once more with
a named color. There is no new dependency or application configuration.

## Results on Linux x64

| Claim for terminal rendering | Result | Evidence in the archive |
| --- | --- | --- |
| Original suite | Passed twice at `67d9f75` and on the edit with original tests. 155 tests and 17 doctests passed per side. | orig, repeat, edit-orig and doc logs |
| Protected suite | Passed 156/156 at `80daffd` and `fd4656d`. | pinned.log, edit-pinned.log |
| Public values and ownership | Passed all 16,777,216 RGB triples with COLORTERM absent. All 16 names and 256 indexed colors passed in each mode. | base.obs, repeat.obs, original.obs, edit.obs |
| Other modes and Display | Passed a 13³ grid each for truecolor, 24bit and TRUECOLOR. Checked styled Unicode, two embedded resets and both override states on the grid, names and indexes. | [observer](sg57/palette.rs), matching observation summaries |
| Controls | Swapping the two environment comparisons preserved every result. An incorrect red reference failed on both versions. | equivalent.patch, equivalent.obs, original.wrong, edit.wrong |
| Native faults | Passed 15/15 before and 19/19 after. Zero survivors, retries from cache or invalid outcomes. Both closing baselines passed. | base-run.json, step-run.json |
| Ordinary publication | Accepted `ee62d90`. Two records produced one identical ledger line. Guard accepted `339bb9a` and its restored clone. | verdict.json, ledger.jsonl, record and guard logs |
| Solver transfer | Unsupported. No query or solver credit. | SG56 covers trial thresholds only. |

The [observer](sg57/observe.sh) compiled the actual library with rustc
and checked each value against an independent signed-distance loop and
packed RGB constants. It asserted both strings and both Cow variants
before counting hits. The files retain counts and failures. The full
RGB grid covers direct fallback conversions. Full formatted strings were
checked on the smaller grids. The oracle was formatted after the first
two runs and rerun on the original. All five summaries match.

### Why the extra test mattered

The two [plans](sg57/plan.json) planted just one fault in the rendering
functions, an empty environment key. Existing tests caught it. The
[three hand-planted faults](sg57/challenge.sh) challenged different
behavior. Each had the same outcome before and after the edit.

| Change | Original 155 tests | With the shared pin |
| --- | --- | --- |
| Bright cyan foreground 96 → 95 | Missed | Detected the magenta code |
| Red channel 205 → 206 | Missed | RGB (103, 0, 0) returned black 30 instead of red 31 |
| Remove the blue squared distance | Seven failures | Eight failures |

The original rendering code received the test first. No native plan
survivor was available for step pin. The manual faults have their own
patches and test logs. The ordinary check included compute_style and
caught its 14 mutations on both sides. A check for 15 identical mutant
hashes failed. The remaining site changed the same environment key in
two different files. Reconstructing both mutated files reproduced each
digest. Four new faults reversed the wrappers or the selector conditions.
All four were detected. Keep these results separate from the manual panel.

## Accounting

[Measurement](sg57/measure.py) compares identical paths, removes only
test modules and the test import for production counts, and checks that
the embedded tests match. Lines here are the density tool's counts.

| Population | Tokens | Syntax nodes | Lines |
| --- | ---: | ---: | ---: |
| Rendering prefix including enum and imports | 1,372 → 840 | 1,155 → 595 | 194 → 101 |
| Production color.rs | 1,936 → 1,404 | 1,640 → 1,080 | 248 → 155 |
| All six production modules | 7,665 → 7,133 | 6,299 → 5,739 | 1,122 → 1,029 |
| Entire color.rs including tests | 3,281 → 2,749 | 2,382 → 1,822 | 388 → 295 |

The production file passed density at 27.48%. The mixed file remained
marginal at 16.21% against the 20% threshold. The ordinary verdict counted
14,252 → 13,720 tokens including embedded tests. Across production,
nodes fell 8.89% and lines fell 8.29%. The diff added 60 and removed
153 physical source lines. The test added 138 lines plus four lines of
Cargo registration. Including that protection, the crate gained 49
physical lines. Research support adds 109 lines of scripts, 19 of plan
configuration, a 62-line trial declaration and a 49-line archive audit.
The checked-in observer is the same code as the trial test.

Joint measurement reported 109 functions on both sides, 128 → 129
call occurrences, 158 → 161 edges and 7 → 10 module hops. Inspect
before.json and after.json. Four added edges match the name `from`
in local modules to calls of `u32::from` on bytes. Those calls use the
standard library. Keep the raw counts and the real extra selector call
visible. The simplification is removal of duplicate mappings and an
intermediate allocation. No runtime benefit was measured.

## Failed attempts and replay

The first plan named a helper absent on the baseline. The corrected
plan uses the functions present on each side. The ordinary check
automatically included the added and removed functions. Two unconfigured
runs failed 40 tests each with no terminal colors. The second plan was
void. Both arms then used the package's own CI settings
`CLICOLOR_FORCE=1 COLORTERM=truecolor`. ANSI formatting in nextest
hid the runner marker, leaving the first fault inconclusive. The final
plan disables color only in the runner's output. The normalized Cargo
manifest disables test discovery. The 155-test count and surviving
control exposed the missing registration. Adding a test target made
the count 156. No existing test or threshold changed.

Use a disposable Linux x64 container. The run used rust:1.98.1-bookworm,
the repository's nextest 0.9.143 installer, a frozen lesscode-core 2.5.1
debug binary named core, and Python 3.11.2 for research accounting.
The evaluator came from the existing native target. Its executable
digest is known, its precise build revision is unverified.
See tools.sha256 and source.sha256. Fetch the locked dependencies for
x86_64-unknown-linux-gnu before disconnecting networking. No generator,
seed or model service was used. The frozen limits held.

From a copy of the sg57 directory with core on PATH, use a fresh directory
for the following commands. The archive SHA-256 is
`cf6cfd87330f2f3b48bd9adf6c5646c5e5c2f20c3fd7fdd45480640fb1448337`.

```bash
mkdir evidence metrics
tar -xJf receipts.tar.xz -C evidence
(cd evidence && sha256sum -c SHA256SUMS)
sha256sum -c evidence/support.sha256
git clone -b main evidence/colored.bundle repo
cd repo
python3 ../evidence/audit.py ../evidence
core step guard --branch main --revision HEAD
python3 ../measure.py 80daffd fd4656d ../metrics > ../metrics/measures.log
cmp ../metrics/measures.log ../evidence/measures.log
```

For fresh checks use an isolated clone at `ee62d90` on main. Run
`core step check --declaration .kiro/specs/sg57/step.json --work ../check`
followed by `core step record --declaration .kiro/specs/sg57/step.json`
twice. Commit only verdict and ledger, then run guard. For the individual
arms run `bash ../observe.sh original "$PWD/../metrics"` at `80daffd` and
`bash ../observe.sh edit "$PWD/../metrics"` at `fd4656d`. Run challenge.sh with base
and edit respectively. To repeat the unprotected edit, restore only
Cargo.toml from `67d9f75` and move tests/palette.rs outside the copy
before testing. Use `cargo nextest run --color never --locked --offline --test-threads 4 --no-fail-fast`
and `cargo test --locked --offline --doc` with the CI settings above.

## Next decision

Keep this concrete result separate from the solver gate. A human
selected the scope, wrote the oracle, planted the three additional
faults and wrote the replacement. No upstream change or production
approval follows. A useful next test would ask whether ordinary planning
can expose one of the two known misses without being handed its patch.
Retain these cases as disclosed controls, outside any blinded score.
