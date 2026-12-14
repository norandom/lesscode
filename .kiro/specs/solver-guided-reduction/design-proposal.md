# Proposed integration for review

The [provisional design for review](design.md) records the current coupled AFL/SMT workflow.

Follow one operation from source to a recorded decision. Use the existing
[driver](../../../native/src/adapters/driver/bound.rs) and
[step lifecycle](../../../native/src/step/) as the integration points.

| Stage | Producer and consumer | Observable check |
| --- | --- | --- |
| Discover and plan | Discovery supplies a reviewed scope to step plan. Rust adapters derive a baseline transition or expression model and a concrete runner. | Print eligibility, solver preflight, bounds and missing effects before editing. |
| Protect | Replay recorded inputs on the baseline twice. Exercise controls in isolated copies and turn useful distinguishing inputs into regression cases. | An unstable baseline or failed control disqualifies the affected comparison. |
| Edit and check | Rust derives each model independently and checks the [full effect path](design.md#validate-the-full-effect-path). Step check invokes the equivalence solver only for covered pairs. | Replay both programs independently. Compare all public effects through termination and link the first difference to its source and input. |
| Repair a divergence | Replay the original witness, then minimize it while preserving the same divergence. Give both cases to the agent. | A repaired candidate must survive the accumulated corpus and a fresh solver query. |
| Decide on the reduction | Apply the [reduction decision](acceptance.md#reduction-decision) to the checked replacement. | Identify the net saving and the complexity removed. Keep the current version if the benefit is insufficient. |
| Record and guard | The step verdict carries obligations from the plan. Record validates evidence and guard rechecks its binding to the recorded revision. | Dropping a pair or substituting a previous receipt fails closed. |

## Reuse and gaps

Use the existing language packs and Rust parsing dependencies before adding
parsers. Start with finite tags, comparisons, branches, explicit state updates
and bounded histories. Encode a difference as a disjunction over observations
at every reachable prefix, including termination. Mark opaque calls explicitly.
Never treat an unreachable suffix after early termination as a new transition.

Reuse [target parsing](../../../native/src/adapters/driver/bound_target.rs),
[pinned process execution](../../../native/src/adapters/driver/solver.rs)
and witness replay. The current driver consumes supplied expressions and
enumerates cases. Its comparison checks whether predicted and observed
*differences* align. Add independent per-arm validation against concrete
observations, including the control where both models make the same mistake.
Retain compatibility for manually supplied targets.

Keep complete enumeration for small domains. The historical [finite verifier](../../../native/src/pure_verifier.rs)
builds a Cartesian product before truncating it. Check domain size with
overflow detection before allocation in the active driver. For larger domains evaluate a separate
budgeted search over concrete inputs. Never present that sample as a complete
census or feed a truncated range to the solver under the original label.

Use a shared, versioned representation of typed inputs and event sequences.
Mutate values around guards, splice event prefixes, repeat or delete operations
and vary termination. Keep invalid-input tests in a declared class. Prefer
cases reaching a new transition, and preserve replayable witness bytes even
when a mutator changes upstream. Solver output can seed mutations. Source
faults used for scoring remain hidden from input selection.

## Contradictions and disposition

| Authority and evidence | Disposition | Affected consumers |
| --- | --- | --- |
| [Earlier roadmap exclusions and later state direction](../../steering/roadmap.md) and [state brief](../state-consolidation/brief.md) | The owner requested automatic bounded SMT here. Keep prior slice exclusions historical. Existing brief approval status remains unchanged. | Discovery, state and refactoring skills |
| [Compression §5](../constraint-guided-compression/requirements.md#L190), [loop §9](../deconvolution-loop/requirements.md#L250), [native §5.4](../deconvolution-native-core/requirements.md#L53) | An invalid control voids the differential result. Preserve other evidence. An outstanding required check blocks recording acceptance. | Step verdict, ledger and guard |
| [Owner port decisions](../../corrective-tasks.md#L145) | Inventory R140 Python machine discovery and R146/R147 Java guard and look-ahead lowering against the shipped packs. Preserve the outstanding generic Rust port obligations and run their controls before claiming those capabilities. Keep specimen-specific rules outside core. The [library](../../../native/src/lib.rs#L20) still exports the finite verifier marked for removal. Check downstream use before retirement and keep it out of the new execution path. | Adapters, capability report and regression suite |
| [Closure](../native-deconvolution-closure/requirements.md) and [corrective port](../../task_75_handover.md) | Finite enumeration and SMT have different evidence. Keep both identities. Validate the integration against a real solver. | CLI, reports, CI |
| [Technology](../../steering/tech.md) and historical CrossHair references | Retain verifier controls in Rust. Reuse external native Z3. Target runtimes remain explicit. | Installer and adapters |
| [Discovery scope](../responsibility-discovery/requirements.md) | Keep discovery read-only. Plan and check own execution. | Agent and command index |

Open before design approval are the demonstrated semantic subset, solver
distribution and licensing per platform, compatibility of old declarations,
receipt schema, bounded resource costs and independent gate review. No new
production dependency has been selected.

## Deployment amendment · 2026-12-13

[R224](../../../docs/research/2026-12-13/02-native-deployment.md) reproduced
the Unix setup gap. Move the behavior of scripts/install-skills.py and
scripts/lesscode-setup.py into a shared Rust setup entry point. Keep shell
and PowerShell as download and launch wrappers. Preserve platform-specific
paths and permissions, the existing model.env format and the ability to
install skills without enabling model or solver setup. Use the same entry
point on Windows. Verify compatibility before retiring existing helpers.
Keep native Z3 as an explicit checked executable. A Rust implementation
does not require linking the solver into the application.

The pack-driven site inventory in native/src/adapters/driver/sites.rs gives
locations. The runner's suite results do not say which input reached which
branch. Prototype input-scoped observation in disposable copies. Feed
observations to a Rust scheduler and direct the solver to unresolved modeled
decisions. Use the same typed cases for all backends. Persist only replayable
cases and bounded evidence. Confirm differences on uninstrumented copies.
A target runtime remains the responsibility of the analyzed project.

## Shared representation and independent verification

Use the [Rust representation and decision table](acceptance.md) across the [three open work streams](brief.md#open-work-streams--owner-direction-2026-12-14). Use [the updated gate](prototype-gate.md#sg13-and-owner-decision) to distinguish the demonstrated Rust workflow from open production work.

## Bounded SMT workflow after SG12

[SG12](sg12.md) supports a narrow integration design. Preserve the
ordinary plan, check, record and guard commands. Keep solver scheduling
independent of input generation experiments. Design approval is open.

| Boundary | Proposed contract | Remaining decision |
| --- | --- | --- |
| Plan | A Rust adapter recognizes a supported transition and its complete observation contract. Store a required check with the base, source identities, adapter version, solver pin, bounds and observations. Preflight after determining eligibility. | Define the recognized syntax and unsupported cases without a specimen hash. |
| Check | Derive the two models independently and compare every predicted integer to the corresponding observation. Report a reproduced difference with its input. Distinguish invalid evidence from a confirmed difference. | Version the integer projection so legacy targets with other report encodings keep their contract. |
| Record | Verify the immutable plan and receipt manifest before appending an accepted entry. Hash the exact verdict bytes that were validated. | Keep the expected run with the step and define artifact retention for later checks. |
| Guard | Verify the same evidence against the judged revision without executing project code. Keep overrides distinct from an accepted SMT claim. | Preserve the checks below when integrating with existing branches and ledgers. |

The [native patch](../../../docs/research/2026-12-13/sg12/native.patch)
is a disposable test of these boundaries. Keep the replay as an
acceptance fixture. Exclude its fixed paths, branch rules and process
assumptions from the production contract.

### SMT evidence review

[R238](../../../docs/research/2026-12-13/16-smt-contract.md) found that
the SG12 revision rule rejects the normal evidence commit. The following
proposal resolves the questions above for a bounded follow-up. It remains
unapproved. Keep SG12 as historical evidence.

#### Lifecycle contradictions and disposition

| Authority and consumer | Conflict in [SG12](../../../docs/research/2026-12-13/sg12/native.patch) | Proposed decision |
| --- | --- | --- |
| [Requirements 1.2–1.4](requirements.md), plan and check | Plan reads working bytes and scope. Check tests one baseline blob even outside that scope. | Classify the selected dependency closure once from the resolved base. Recompute from the same inputs at check. Require an exact match. |
| [Requirements 2–3](requirements.md), extractor and driver | The patch interprets every Int target as an integer report. SG11 also compares structured traces. | Version the observation schema separately from the solver sort. Preserve ordinary target behavior. |
| [Requirement 5.1](requirements.md), record | Record rereads the verdict after validation. The prototype identifies a run by revision alone. | Pass the validated snapshot into append. Identify each check attempt separately. |
| [Step workflow](../../../docs/steps.md), guard and CI | A committed verdict moves the tip. SG12 requires the exact checked commit and local proof files. | Separate the checked commit from one directly following evidence commit. Verify from Git objects alone. |
| [Step workflow](../../../docs/steps.md), branch discovery | Undeclared branches pass. SG12 recognizes one literal branch. | Resolve the required step from the plan and project policy. Refuse a missing or ambiguous declaration for that step. Leave unrelated branches alone. |

#### What the plan covers

[R246](../../../docs/research/2026-12-14/05-dirty-planning-input.md)
observed divergent source identities for a dirty measurement helper in
a completed SG14 plan. [R247](../../../docs/research/2026-12-14/06-selected-source-preflight.md)
checked selected Rust source bytes before planning. It refused the dirty
helper and accepted an unrelated edit.
[R248](../../../docs/research/2026-12-14/07-selected-test-input.md)
then changed a selected integration test with all seven sources fixed.
The plan still completed, and its mutation receipt matched the working
test tree. Check the selected test paths and bytes against the same
base before mutation work. [R249](../../../docs/research/2026-12-14/08-selected-test-preflight.md)
refused edits, additions and deletions under the selected test prefix before
mutation work and accepted the unrelated edit. [R250](../../../docs/research/2026-12-14/09-snapshot-plan.md)
ran the driver and function analysis from the classified commit. Its plan
matched the clean control after a live integration test changed and failed
to build. The six controls cover a fresh plan on one plain-file specimen.

Resolve the base once. Bind the declaration, selected operations, callers,
helpers, test inputs, manifests, locks, build settings and observer to their
paths and content. Reject a dirty planning input. Include the adapter and
schema versions, solver digest, commands, corpus, controls and resource
limits. Retain the plan digest and branch-to-step mapping with the step
that requested the check. Compare them with the declaration at check,
record and guard. A submitted receipt alone cannot establish what was
required.

For the first adapter restrict recognition to the reviewed accounting
transition. Require resolved request, retry and termination edges, known
initial state, exhaustively matched event variants, and source spans for
every read, update and return. Permit only modeled comparisons, branches
and counter arithmetic with proven ranges. Reject unresolved calls, hidden
writes and uncertain rounding or overflow. Freeze four event values,
lengths zero through five and one repair. A changed execution input outside the
selected closure requires replanning. Classify gaps per observation before
solver preflight. If extraction fails on the edit, retain the obligation
and report invalid evidence. Never infer eligibility from solver presence.

Use an explicit versioned attempted-request projection with a JSON integer
in the signed 64-bit range. Reject missing, duplicate or extra case IDs,
strings, floats and out-of-range values. Derive each arm from its own
source. Compare predictions to that arm for every prefix including the
empty history. Preserve separate concrete checks for replies, billing,
counts, errors and termination. A matching integer cannot clear a trace
difference. Keep legacy targets on their existing comparison path.

#### What travels with an accepted step

For each required pair, the manifest must bind the following evidence to the
same plan, revisions, observation boundary and attempt under
[§10](requirements.md#10-validate-the-observable-effect-boundary).

- Per-side source and build identities, adapter version, modeled operands,
  verified invariants and the coverage comparison. For reconstruction, include
  the reviewed surrounding implementation, generated code, compiler outputs
  and normalization rules.
- The frozen corpus, repeated baseline recordings, ordered public records
  from both implementations, per-side prediction comparisons and witness
  replays.
- The bounded difference query, solver identity, result and any assignment.
  Record a withheld query and its reason on incomplete attempts. A successful
  command exit alone cannot establish that the required artifacts exist.

Check validates the content before accepting. Record and guard verify the
same manifest and reject missing, stale or substituted artifacts. Retain the
[R268 false acceptance](../../../docs/research/2026-12-14/27-stream-criterion-adoption-decision.md)
as a regression case for the coverage decision.

1. Check a committed candidate C against the pinned base. The invoking workflow
   assigns a fresh attempt ID before each check, including retries. Retain
   the expected ID with the plan. Starting a retry invalidates the previous
   selection, even if the retry fails. On success retain the manifest digest
   with that ID. Carry the ID in each receipt and the manifest.
   Link repairs to the refused attempt and replay its witnesses. Preserve
   independent checks. Record invalid evidence separately from confirmed
   differences, including the first divergent event and replay input.
2. Store a manifest of relative artifact paths, lengths and SHA-256
   digests. Require exactly one target and result per planned pair and
   length, their queries, answers, census, concrete records, controls and
   applicable witness replays. Bind these to the plan, C, attempt and
   executable identities. Include the manifest digest in the verdict.
   Keep the verdict and ledger outside the manifest to avoid cycles.
3. Record reads the verdict once. Validate the snapshot and artifacts,
   then derive the entry and verdict digest from that snapshot. Require
   the same C and ledger predecessor at append. A repeated identical
   record is idempotent. Reject conflicting entries and leave the ledger
   unchanged on refusal.
4. Commit the bundle as E with sole parent C. Guard at E requires the
   complete declared bundle and exactly one matching ledger append over
   C. Allow only the registered output paths, disjoint from all execution
   inputs. Check file types, modes and bytes. Reject empty advances,
   merges, rebases, extra changes and missing objects. A local check at C
   can report readiness to record. It cannot certify a push using files
   on disk. A new candidate needs a new check.
5. For a required step compare the expected run, plan and manifest digest
   with the supplied evidence at record and guard. A missing, altered or
   different-run result blocks acceptance even for identical source. If
   the expected run cannot be established, repeat the check before recording.
   Guard executes no project code. Preserve historical ledger entries without
   inferring SMT coverage. Report a policy-authorized override only as
   overridden, with its reason and exact content binding.

#### Owner decision after SG13

[SG13](sg13.md) exercised transfer with a producer-supplied fixture.
[R240](../../../docs/research/2026-12-13/18-smt-checkout.md) demonstrated
that selecting B rejected both a receipt and a complete bundle from A for
the same commit. Preserve that regression case. The fixture was one way
to supply the expected values. [R241](../../../docs/research/2026-12-13/19-reduction-decision.md)
makes independent registration optional. The ordinary workflow compares
the result with the run it requested. It makes no claim about a compromised
producer rewriting both the expectation and the result.

See the [bounded design review](prototype-gate.md#bounded-design-review--2026-12-14) for the evidence and remaining gaps.

### Private accounting review

For prefix comparisons preserve the original scheduled trial count and
initial state throughout replay. The stop guard reads that count before
each trial. Record the trial index and first differing observation,
including termination when only one arm continues. Distinguish the full
witness from a minimized input and replay both under their declared
parameters. The two archived baseline rows and the inclusive-stop witness
give concrete checks for this contract. [R244](../../../docs/research/2026-12-14/03-bounded-design-review.md)

Use the verified private move as a positive recognition control alongside
the renamed baseline. Test an unsupported write in the selected method
after planning. This exercises the obligation after a definition moves
across a module boundary. [Recognition controls](../../../docs/research/2026-12-14/03-bounded-design-review.md#next-bounded-check)

### Recording independent refusals

Recheck a planned obligation's base and candidate source coverage when
another criterion refuses the edit. Report an unsupported candidate
alongside a surviving fault. If classification succeeds but another
criterion already refused the edit, report the required solver run as
pending. The SG14 extra write reproduces the lost diagnostic in the
earlier scheduling order. [SG14 results](../../../docs/research/2026-12-14/04-accounting-recognition.md)
