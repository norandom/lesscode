# v2.4.0 implementation plan · approved 2026-12-12

2026-12-12. The owner approved the combined release scope and
[Python-first design](design.md) and directed task planning.
[Requirements](requirements.md) and the [RD10 assessment](rd8-gate.md)
bound this plan. The owner approved all nine tasks on 2026-12-12. R222's Flask edits are
research only. Do not copy the disposable example into the production tree.

Run in the foreground on main in numerical order. Each numbered task
depends on its predecessor. Use one commit per completed change, with
inline review and fresh evidence. Check storage before builds and follow
[testing](../../../docs/testing.md) and [CI validation](../../../docs/ci-validation.md).
Register new native modules in native/complexity-budgets.json without
weakening existing ceilings. Preserve unrelated work and existing receipts.

## 1 · Snapshot and starting function

- [x] **1.1 Freeze the discovery contract and inventory** (requirements 1, 4, 5).
  Define the separate responsibility-discovery-v1 receipt with physical
  paths, roles, pack and input digests, visited and excluded counts,
  diagnostics, limit status and required review. Reuse native/src/scope.rs
  path checks for explicit repository, source and test roots. Track declared
  import roots separately. Include supplied manifest and lock identities.
  Reject stale references, root escapes, links, mappings to the same module
  and overlapping roles. Test relocation, deterministic order, changed
  bytes and paths, 100 vs 101 files, non-Python exclusions and missing roots.
  Never import a specimen. A fixture with top-level side effects must leave
  no marker.
- [x] **1.2 Locate a unique declaration and index calls** (2, 4).
  Reuse the Python pack, driver tree and function ranges. Record class
  and function owners, physical path and span for each direct call,
  distinguishing a module caller. Support file, name and optional line.
  Test nested functions, repeated method names, overloads, module scope,
  parse errors and missing or ambiguous seeds. Verify line disambiguation
  and the R222 stream_with_context refusal. Stop with explicit diagnostics
  if inventory or parsing fails.

## 2 · Responsibility evidence

- [ ] **2.1 Find direct callers and helpers** (2, 4).
  Feed one joint source set into metrics::measure_call_layers. Retain
  resolved byte identities and unresolved findings separately. Restrict
  the reported neighborhood to the seed's incoming and outgoing calls.
  Match R220's 16 initial bindings under declared roots. Keep same-name
  alternatives, external calls and unsupported syntax visible. Confirm
  that scope-calls-v2, internal call metrics and their tests remain unchanged.
- [ ] **2.2 Explain explicit import links** (2, 3).
  Add Python-specific suggestions outside the generic driver for bare
  imports, module aliases and one witnessed re-export. Keep source,
  import, export and target locations and the resolver's original status.
  Apply the R221 and R222 controls for wildcard and competing imports,
  shadowing, patches, overwritten exports, parent attributes, ambiguous
  roots and unrelated inner imports. Recover all six missing positive
  links without redirecting the six Werkzeug wrapper calls. Require a
  reviewable unknown for contested targets. No runtime dispatch claims.
- [ ] **2.3 Separate state and test leads** (3, 4, 5).
  Connect direct assignments to the originating call. Distinguish field
  mentions from proven writes and flag uncertain receiver identity. Separate
  direct test calls from possible tests of a caller. Check Flask debug
  assignments, reads at 653 and 654, the uncertain current_app receiver,
  Click's display field and the Blueprint override test. Include external
  delegates and exports without claiming coverage. Dedupe by physical
  span and reason, preserving distinct sites and conflicting evidence.

## 3 · Command and agent workflow

- [ ] **3.1 Expose the command and validate it from real seeds** (1–5).
  Add discover to native/src/cli_deconvolute.rs alongside MeasureScope.
  Implement the approved invocation, help, JSON stdout and nonzero error
  and truncation behavior. Reject unsupported languages. Verify repeated
  output and clean stderr on success. Use small offline fixtures in native
  CLI tests. Separately replay the pinned R220–R222 inventories from source
  with no supplied callers or expected lines. Require every R222 direct
  site, both static callers, the kwargs helper, test and export, all debug
  locations and no false direct targets. Check all exclusions and controls.
  Record observed misses separately. Block release on a regression.
- [ ] **3.2 Package the reviewed workflow** (5, release direction).
  Update the five existing skills where relevant, docs/agents.md and the
  README. Demonstrate seed selection, uncertainty review, separate test
  paths and matching production paths in joint measure-scope and the plan.
  Preserve the manual fallback for older binaries and other languages.
  Build the skills ZIP with the release archive recipe and exercise the
  bundled installer in all seven layouts using tests/test_install_skills.py
  under pytest-xdist. Verify a packaged example against the built CLI.
  Distinguish installer checks from live client validation.

## 4 · Release verification and publication

- [ ] **4.1 Prepare and qualify one release commit** (1–5, release direction).
  Update the native crate version and its lock entry to 2.4.0, README
  badge and docs/releases/2.4.0.md. Preserve the independent model crate
  version. Include Python-only scope, limits and migration guidance.
  Run locked Rust 1.98.1 nextest, doctests, formatting, lint and budget
  checks, Python package tests and existing Dagger evidence and check.
  Revalidate the requirements and collect a traceable result per task.
  Push main per project policy and verify Native core correctness for
  the exact release commit on every hosted job. Record any red job and
  failing test, correct and rerun before tagging. A Linux-only pass
  cannot establish macOS or Windows readiness.
- [ ] **4.2 Publish and verify the combined release** (release direction).
  Confirm publication authorization, a green exact SHA and an unused
  v2.4.0 tag matching native/Cargo.toml. Use .github/workflows/release.yml
  and the protected release environment. Never bypass signing approval.
  Verify published platform archives, skills ZIP, installers, checksums,
  signatures and provenance using [release signing](../../../docs/release-signing.md).
  Smoke-test the downloaded command and packaged example on a supported
  host. Report the release URL and exact commit, or the specific failed
  or waiting step. Record external publication evidence in the handover.
  Do not move an existing tag.

## Inline review of the plan

The first two groups establish a read-only library before CLI wiring.
The CLI acceptance run starts from seeds, avoiding the supplied-location
shortcut in R221. The release step consumes the exact tested commit.
The first public change is gated on task approval and implementation.
No new parser, automatic editing, new language, solver or client-specific
plugin is included. Each requirement maps to both an implementation
check and the end-to-end command. Task approval and signing are distinct.
