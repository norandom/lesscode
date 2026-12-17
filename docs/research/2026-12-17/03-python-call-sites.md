# R311 · Python call positions exposed a lost stream read and a changed helper

**Revise.** When itsdangerous loaded invalid bytes, the original
consumed all three before raising BadSignature. The faulty edit left
all three unread. Both passed 41 tests. A disposable Rust comparison
linked each observation to a call in the reviewed source and refused
the difference. With a different runtime binding the same public
result hid a changed helper. Preserve both the source binding and
the observed target. The experiment still needed a handwritten
observer and could not establish which signers were reachable.

- Written 2026-12-17 at 13:19 UTC. Protocol fixed at 13:13 UTC.
  The live commands ran 13:16:05–13:17:03 UTC, with an evaluator
  correction between runs. Archive checks finished at 13:17:59 UTC.
- H-ULS-K follows [R309](01-python-cursor.md) and
  [R310](02-reviewed-planning.md). Bounded design study with a
  [prior protocol](uls-binding/protocol.md) at 38f4bcc, frozen
  programs at fc31e06 and a [dated amendment](uls-binding/amendment.md)
  at 9d2a01b. Completed with a failed prediction.
- [Requirements 4.1–4.3, 5.1–5.4 and 9.5–9.7](../../../.kiro/specs/unified-language-support/requirements.md)
  inform the [decision](../../../.kiro/specs/unified-language-support/design.md#python-caller-state).
  The [gate](../../../.kiro/specs/unified-language-support/prototype-gate.md#current-disposition)
  remains open.

## What would disprove the choice

A callee name and line alone cannot tell which call to want_bytes
ran. A line in Serializer.load contains both the stream access and
the enclosing call. Can existing discovery and CPython instruction
positions distinguish all four selected calls without matching them
by hand in each history? Reject a wrong match, lost effect, missed
rebind or complete verdict while dispatch remains open. Keep the
two ordinary discovery results even when comparison fails.

## Frozen comparison

See the [replay instructions](uls-binding/README.md), [input hashes](uls-binding/inputs.sha256),
[tools and specimen identities](uls-binding/frozen.sha256) and
[build](uls-binding/build.txt). The Linux container used CPython
3.11.2, Rust 1.98.1, the [Group A binary](../2026-12-16/uls-a/README.md)
and its Python pack. The five R309 histories carry the eight
itsdangerous 2.2.0 sources, pyproject.toml and test_serializer.py.
Only the two protected histories include test_cursor.py. Verified
the equivalent, fault and regression against [R303](../2026-12-16/14-ordinary-checked-steps.md).
Other suites and build tools were outside the review.

Add [a test helper and alternate signer](uls-binding/providers.py).
For the alias control import the same helper as convert at line 12
and use it at line 336. For each version, discover load and loads
separately before project execution. Verify the source, test and
configuration hashes against both inventories. Read the one-hop
test_file lead at line 119 as unresolved. Use the same source copy
for a fresh observer process and pytest-xdist with two workers.
The tests and observer have separate invocations.

The [collector](uls-binding/observe.py) uses the caller's instruction
position at the C return from the stream and Python entry to loads,
the helper and unsign. It reads the same stream before, during and
after each load. The [consumer](uls-binding/join.rs) requires one
matching discovery edge per observed span. It compares the ordered
cursor values, input and public outcome separately from the helper
identity. A fourth load rebinds the imported name to a test function
that returns the same bytes. Compare the first three results with the
archived plain runs, the fourth with the invalid default case.
The [controller](uls-binding/study.py) supplies the cases, candidate
names and reference. No per-sample manual matches were needed.

## Results and counterexamples

[Raw outputs](uls-binding/results.tar.xz) and [audit](uls-binding/audit.txt)
cover seven runs, each with four loads. The table gives cursor
positions for the signed input and invalid input respectively.
The alternate and rebound cases also used the invalid input.

| Run | Cursor | Tests passed / failed | Comparison on the default signer |
| --- | --- | --- | --- |
| Original | 29 / 3 | 41 / 0 | Reference |
| Repeat | 29 / 3 | 41 / 0 | Same observations, dispatch open |
| Extra newline | 29 / 3 | 41 / 0 | Same observations, dispatch open |
| Read replaced by getvalue | 0 / 0 | 41 / 0 | Refuse |
| Same fault with cursor regression | 0 / 0 | 41 / 1 | Refuse |
| Repair with regression | 29 / 3 | 42 / 0 | Same observations, dispatch open |
| Aliased import | 29 / 3 | 41 / 0 | Same observations, dispatch open |

- [Source slicing](uls-binding/verify.txt) checked all 112 positions.
  At line 349, columns 26–34 select the read within columns 15–41
  for the enclosing call. Offsets are zero-based and ends exclusive.
  The cursor was already 3 before unsign raised on the missing dot.
  With getvalue the same error left it at 0. Both versions loaded
  the signed value 7. The probe refused all eight faulty histories.
- Discovery resolved both spellings to encoding.py:11. In every
  fourth case, the actual call entered providers.py:4. The error and
  cursor were unchanged. All seven conflicts remained visible,
  including the two alongside a concrete refusal.
- With only one invalid sample supplied to the consumer, the observed
  signer was Signer at line 244. The output retained TimestampSigner,
  Other and the test-local BadUnsign alongside Signer. Other returned
  7 instead of raising on the same bytes. The [initial check](uls-binding/live.txt)
  expected three definitions and failed. Inspection confirmed a fourth
  at test_serializer.py:103. The [corrected check](uls-binding/review.patch)
  requires all four. It reused the original outputs. These are name
  matches. The collector skips decorated definitions, including the
  two overload stubs here. Reachability of every match is unknown.
- Six altered packets stopped with Rust assertion failures (exit 101).
  They changed a snapshot or attempt, removed a use span, reversed
  events, omitted cursor state on both sides or withheld runtime
  evidence. The last control removed the trace after execution.
  No toolchain was uninstalled. Each failure left independent files
  available but produced no structured gap. Two fresh archive audits
  matched the live decisions and each other.

## Cost and design consequence

The [six remaining runs](uls-binding/continued.txt) used 0.491–0.581
seconds each excluding pytest. The original upper bound was 2.20
seconds. All met five seconds. The 42 live commands took 14.7435
cumulative seconds, at most 1.70 each. The 14 live consumer calls
and 28 audit calls stayed below 60. The isolated build took 4.79
seconds. Scratch measured 164,800 KiB including the replay copy.

Count 84 Rust lines, 60 observation and provider lines, 201 controller
and verification lines, 38 shell lines and six manifest lines.
Seven added patch lines, 22 replay command lines and two changed
fixture lines bring the total to 420 of 450. The generated lock adds
105 data lines. Reused discovery spans 768 lines in five files
excluding dependencies. The former 42-line manual observer and its
evidence remain. No production code, dependencies or callers changed.
No compression or elapsed time saving was measured.

Keep use positions for this CPython subset. The mapping assumes these
frames, four known operations, one stream, a fixed order and available
debug positions. The adapter chose which calls to record. The probe
hardcodes the affected observations and always withholds completeness.
It assumes a trusted reference and controller. A copied identifier
cannot authenticate a trace. The experiment did not derive receiver
reachability, establish execution identity across workers, validate
a solver model or run the ordinary mutation, publication and guard
path. Those limits preclude qualification or adoption.
