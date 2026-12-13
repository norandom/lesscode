# Proposed integration for review

Follow one operation from source to a recorded decision. Use the existing
[driver](../../../native/src/adapters/driver/bound.rs) and
[step lifecycle](../../../native/src/step/) as the integration points.

| Stage | Producer and consumer | Observable check |
| --- | --- | --- |
| Discover and plan | Discovery supplies a reviewed scope to step plan. Rust adapters derive a baseline transition or expression model and a concrete runner. | Print eligibility, solver preflight, bounds and missing effects before editing. |
| Protect | Replay recorded inputs on the baseline twice. Exercise controls in isolated copies and turn useful distinguishing inputs into regression cases. | An unstable baseline or failed control disqualifies the affected comparison. |
| Edit and check | The agent changes code. Rust extracts the candidate independently. Step check invokes the shared solver driver with frozen inputs and fresh outputs. | Compare return values, state and errors after each event. Link the first differing observation to the source and input. |
| Revise | Replay the original witness, then minimize it while preserving the same divergence. Give both cases to the agent. | A repaired candidate must survive the accumulated corpus and a fresh solver query. |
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

Use the [Rust representation and decision table](acceptance.md) across the four work streams. Design review remains pending the real-code prototype.

## Bounded SMT workflow after SG12

[SG12](sg12.md) supports a narrow integration design. Preserve the
ordinary plan, check, record and guard commands. Keep solver scheduling
independent of input generation experiments. Design approval is open.

| Boundary | Proposed contract | Remaining decision |
| --- | --- | --- |
| Plan | A Rust adapter recognizes a supported transition and its complete observation contract. Store a required check with the base, source identities, adapter version, solver pin, bounds and observations. Preflight after determining eligibility. | Define the recognized syntax and unsupported cases without a specimen hash. |
| Check | Derive the two models independently and compare every predicted integer to the corresponding observation. Report a reproduced difference with its input. Distinguish invalid evidence from a confirmed difference. | Version the integer projection so legacy targets with other report encodings keep their contract. |
| Record | Verify the immutable plan and receipt manifest before appending an accepted entry. Hash the exact verdict bytes that were validated. | Choose storage for the trusted plan and immutable artifacts across machines. |
| Guard | Verify the same evidence against the judged revision without executing project code. Keep overrides distinct from an accepted SMT claim. | Specify how evidence-only commits, rebases, missing declarations and earlier ledgers are handled. |

The [native patch](../../../docs/research/2026-12-13/sg12/native.patch)
is a disposable test of these boundaries. Keep the replay as an
acceptance fixture. Exclude its fixed paths, branch rules and process
assumptions from the production contract.
