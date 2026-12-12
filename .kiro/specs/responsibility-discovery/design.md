# Responsibility discovery for v2.4.0 · approved design

**Approved by the owner on 2026-12-12** with the direction to proceed to task planning. The owner approved targeting a combined release
with discovery and agent integration. [R222](../../../docs/research/2026-12-12/05-flask-seeds.md)
supports a Python-first, read-only command. No specimen installation,
network use, code execution or new parsing dependency during discovery.

## User experience

From a repository with src and tests, an agent can ask which files are
involved in serving a static file. Proposed command for the Flask case

```sh
lesscode-core deconvolute discover --lang python --root . \
  --source-root src --test-root tests \
  --file src/flask/helpers.py --function send_from_directory
```

Return deterministic JSON on stdout in a new responsibility-discovery-v1
receipt. Group incoming calls by qualified owner with individual source
locations. Show the outgoing helper, public export and external delegate.
Separate test calls, possible indirect tests, writes, field mentions and
unresolved references. For example, show both static-file callers, the
test through flask.__init__, and Werkzeug as an external lead. Mark the
result as requiring review even when no unresolved calls were found.

## Boundary and contracts

1. **Inventory** (requirement 1). Accept repeatable, explicit source and
   test roots below the repository. Keep physical paths separate from
   module keys. Reuse native scope path checks, reject escapes, symlinks,
   overlapping categories and ambiguous mappings. Bind sorted paths and
   bytes, roots, pack identity and supplied manifest or lock references
   to the receipt. Report skipped files and unsupported languages. Verify
   the snapshot before reusing suggestions. No automatic dependency scan
   is needed to claim a binding to a supplied manifest.
2. **Seed** (requirements 2 and 4). Match file and declaration name with
   an optional declaration line for duplicates. Reject absent, ambiguous
   or invalid inputs without guessing. Parse each authorized Python file
   with the existing pack. Index named functions by path and bounds,
   retain class context, map calls to their innermost enclosing function.
   Keep the module caller distinct. The initial budget is 100 Python files
   and one direct hop in either direction, plus one explicit re-export
   and a separate pass for adjacent test leads. Stop visibly on overflow.
   No implicit expansion outside the declared roots.
3. **Edges** (requirements 2 and 3). Use measure_call_layers with full-file
   spans and declared module roots. Preserve its bindings and unknowns.
   Where it cannot resolve a call, inspect explicit imports and unique
   top-level targets as separate suggestions. Retain the import, alias,
   optional re-export and target spans. Veto conflicting imports, patches,
   shadowing and competing modules. Keep same-name calls visible. A name
   or property match alone is insufficient to identify a target.
4. **Effects and checks** (requirement 3). Locate direct assignments of
   call results, list matching attribute mentions and distinguish different
   receiver spellings. Keep call sites in tests distinct from possible tests
   of a caller. No claims about object identity, order, coverage or runtime
   dispatch. Record unknowns for external, dynamic and unmodeled behavior.
5. **Review and handoff** (requirements 4 and 5). Sort roles, paths and
   spans. Include visited counts, exclusions, limits, diagnostic reasons
   and snapshot identity. Invalid input or parse failure exits nonzero,
   as does a truncated scan, with no usable complete-scope assertion.
   Never change the existing scope-calls-v2 receipt, binding metric,
   comparison verdict or plan automatically. The agent reviews proposals,
   supplies the same accepted production files to joint measure-scope and
   its plan, records additions or exclusions, and keeps tests separate.

## Release boundary

Use the same read-only guidance in the packaged skills and agent guide.
Keep manual tracing available for unsupported languages and older binaries.
Check the command and packaged workflow on pinned examples, stale and
malformed inputs and the R221 counterexamples. Follow the repository's
native test and Dagger workflow. Verify hosted Native core correctness
on the release commit and the signed release workflow. The approval for
the release environment is separate. No upstream Flask code ships.

## Contradictions and disposition

| Authority and evidence | Resolution | Consumer |
|---|---|---|
| R220 shows the CLI drops locations. Existing receipt consumers expect name pairs. | Add a separate command and schema. | CLI, reports, plans |
| R221 and R222 show both false links and overbroad vetoes. | Preserve source witnesses, unknowns and mandatory human or agent review. | Discovery skill |
| R222 used an explicit Git inventory. Requirements need safe enumeration. | Bound traversal to declared roots and verify identity. Filesystem validation remains untested in the probe. | Native scope |
| [Prototype policy](../../steering/prototype-first.md) requires useful removal. Discovery never rewrites. | R222 measured a manually authored replacement separately. No efficacy or automatic adoption claim. | Release notes |
| Existing [native core](../deconvolution-native-core/spec.json) has a distinct approved unlock. | No changes to its verifier, policies or approvals. | Native maintainers |

The 100-file default follows the experimental budget. Large repositories,
indirect dispatch and additional languages remain open. See the [task plan](tasks.md).
