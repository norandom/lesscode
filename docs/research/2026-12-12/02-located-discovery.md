# R219 · Locations separate callers, and one export explains five test calls

- Written 2026-12-12, 17:17 Europe/Berlin. Execution 16:14:52–16:16:30 UTC.
- Completed exploratory RD2 and RD3 following [R218](01-responsibility-discovery.md).
  [Frozen checks and amendment](../../../.kiro/specs/responsibility-discovery/rd2-gate.md)
  cover draft requirements 1–5. Source locations were known before execution.

## Decision and falsification

**Revise the production hypothesis.** RD2 failed one mandatory boundary.
Its source analysis found the public export but could not connect Click's
test through it. RD3 met the narrower witness check on the saved results.
The five calls depended on the explicit export, as required. Any promotion
without the export or a new caller elsewhere would have rejected that rule.
The experiment supports another native fidelity probe only.

## Frozen inputs and method

Reuse the two clean [R218 pins, runtime image and release](01-responsibility-discovery.md#frozen-inputs-and-method).
Add [Werkzeug 3.1.3](https://github.com/pallets/werkzeug/tree/6389612fd1ee1bd93579eed5026e8fd471d04abd),
BSD-3-Clause per LICENSE.txt. Its pinned pyproject.toml specifies Python
3.9+ and MarkupSafe 2.1.1+. requirements/tests.txt describes test tooling.
All three checkouts remained clean. Exclude examples, docs and non-Python
files. For each pinned checkout prepare an independent Git blob manifest
from clean HEAD on the host. Mount their parent at /lab and [rd111](rd111)
at /probe read-only as in R218. Mount Lesscode requirements-test.lock at
/test.lock. Use a separate network-enabled container for the tests.

```sh
for repo in click itsdangerous werkzeug; do
    git -C "$repo" ls-tree -r HEAD -- src tests | grep '\.py$' > "$repo.tree"
done
# Container commands
python /probe/located.py
python /probe/reexport.py
sh /probe/check.sh
```

[located.py](rd111/located.py) SHA-256 b8d32443f11f7fc11365a58d95dfac3c6aa4d9ac5459dde82c82915c03522b8d
checks the file population and Git blobs, invokes native measure-scope
jointly per tree, then independently scans Python syntax for top-level
bindings, enclosing declarations, seed calls and possible reads. Both
arms saw the same source. The AST arm can find sites absent from native
edges. It uses no solver, model or specimen execution.
[Results](rd111/results.json) retain hashes, native edges and syntax evidence.
The single replay matched byte for byte. Caller rows contain path, qualified
owner, definition line, call line and binding line. Other spellings are
unresolved or different targets. No verified runtime dispatch is inferred.

## Evidence and results

| Seed | Source + tests | Native incident files | RD2 selected | Reviewed after RD3 |
|---|---:|---:|---:|---:|
| Click format_filename | 16 + 29 | 4 | 4 | 5 |
| ItsDangerous base64_decode | 8 + 6 | 5 | 6 | 7 |
| Werkzeug sansio.utils.get_host | 52 + 32 | 6 | 4 | 5 |

The review counts include direct tests and exports. I manually added
ItsDangerous exc.py:7 and Werkzeug exceptions.py:238 from the outgoing
exception names. These are one-hop review sets. The ten other Werkzeug
spellings remain visible separately. File volume cannot measure savings.

- Click's two convert definitions at 704 and 857 survived separately.
  The unrelated convert and repr stayed out. A syntactic field match
  connected FileError's assignment at 273 with format_message at 278.
  RD2 lost test_filename_formatting from selection despite recording
  click.format_filename in other spellings. [RD3](rd111/reexport.py)
  joined exactly that path through __init__.py:69. [Five sites](rd111/linked.jsonl)
  at 104–108 returned. Withholding the witness yielded zero promotions.
- ItsDangerous preserved the three implementations, two tests, helper,
  library call, BadData and export. Overloads and the unrelated signature
  method stayed out. Removing signer.py or adding a newline to encoding.py
  in memory failed the inventory check before those inputs reached analysis.
- Werkzeug's native edges missed the same-name wsgi.get_host call to
  _sansio_utils.get_host at 106 and included callers of the wrapper and
  self.get_host. The syntax probe used the module alias at 10 and separated
  those leads from Request.host and the direct test. The negative control
  belongs to MapAdapter at 696. Calls passed as arguments, including
  pytest.raises at tests/test_wsgi.py:68, are outside this direct-call rule.

[Checks](rd111/check.sh) ran selected unchanged tests with pytest-xdist
and [three additional checks](rd111/check_effects.py) for later display,
three decoding failures and wrapper behavior. Dependency downloads retried
after timeouts. [24 cases passed](rd111/tests.txt). No full suites, changed
implementations, fault sensitivity or equivalence claims. No dependencies
were added to Lesscode.

## Limits and next gate

All cases are Python from one organization. The syntax arm uses module-level
names and a single witnessed package hop. It can misread shadowing, repeated
bindings, indirect calls and dynamic exports. Matching self attributes cannot
prove object identity or execution order. The clean pinned trees avoid path
ambiguity. The experiment does not validate hostile paths or stale manifests
paired with stale source. No autonomous discovery, compression or adoption.

Before treating this evidence as native capability, compare the existing
native ranges and conservative binding findings with the same spans and
a fresh adversarial case. See the [spec assessment](../../../.kiro/specs/responsibility-discovery/research.md#follow-up-evidence).
