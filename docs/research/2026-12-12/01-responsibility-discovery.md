# R218 · A call shortlist loses a caller and both public exports

- Written 2026-12-12, 17:11 Europe/Berlin. Execution 16:08:37–16:10:19 UTC on the same day.
- Completed exploratory RD1 following [task 109](../../../.kiro/task_109_handover.md).
  [Draft requirements 1–5](../../../.kiro/specs/responsibility-discovery/requirements.md)
  and [frozen gate](../../../.kiro/specs/responsibility-discovery/prototype-gate.md).
  Manual inspection preceded the freeze. The two diagnostics followed the primary result.

## Decision and falsification

**Revise.** One hop over a joint scope receipt narrowed both review sets.
The hypothesis required every hand-traced obligation to survive individually
and the missing-file control to be detectable. Both requirements failed.
Keep immediate calls as leads. No automatic ownership or production tasks.

## Frozen inputs and method

Pallets [Click 8.1.8](https://github.com/pallets/click/tree/934813e4d421071a1b3db3973c02fe2721359a6e)
and [ItsDangerous 2.2.0](https://github.com/pallets/itsdangerous/tree/096c8d42545d3b68ea21a4f890fb2b2d8979c0bd)
were clean before and after, both BSD-3-Clause per LICENSE.txt. Each pin
binds pyproject.toml and requirements/tests.txt. Click requires Python 3.7+
and Colorama on Windows. ItsDangerous requires 3.8+ and no extra runtime
package. The selected operations use standard library APIs. Build, docs,
typing and test dependencies are separate. No runtime additions.

Use Lesscode 9808ce2 and the checksum-verified v2.3.0 Linux x86_64 core
archive, SHA-256 c542f2b0e1edf3dc36b3ba10d6dd27d65f804f9f9b209ddf378d2a06f8b7e62c.
The first archive glob included the model archive and extraction failed.
Extracting only the core succeeded. Mount the extracted directory and
the two named checkouts read-only under /lab. Mount [rd110](rd110) at /probe.
Run in python:3.12-slim image ID
5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016.

```sh
python /probe/probe.py
core=/lab/lesscode-core-x86_64-unknown-linux-gnu/lesscode-core
"$core" deconvolute analyze --lang python --source /lab/click/src/click/exceptions.py
for pair in click/utils itsdangerous/encoding; do
    repo=${pair%/*}
    "$core" surface derive --root /lab/$repo/src --scope-file $pair.py --scan-dir $repo
    "$core" surface derive --root /lab/$repo/src/$repo --scope-file ${pair#*/}.py --scan-dir .
done
```

[Probe](rd110/probe.py) SHA-256 fdcbdf1d003629fd0f8556b0f0634451a0742fa65a17d14c523d512a29762384.
No network during extraction of call evidence. [Results](rd110/results.json)
retain receipt hashes, pack digest, incident edges and literal mention lines.
One replay matched byte for byte. Source and tests were measured together
for discovery only. No examples, docs, non-Python files or external modules
entered that graph. No solver, model or production plan.

## Evidence and results

| Case | Source + test files | Files mentioning seed | Files from edges | Findings |
|---|---:|---:|---:|---|
| Click | 16 + 29 | 5 | 4 | Three production caller labels for four callers, one direct test |
| ItsDangerous | 8 + 6 | 6 | 5 | Three production caller labels, want_bytes and both direct tests |
| ItsDangerous without signer.py | 7 + 6 | 5 | 4 | verify_signature vanished, exit 0 and no omission warning |

Click types.py lines 745 and 882–926 belong to File.convert and Path.convert.
One types.py convert edge represents both. The labels __repr__ and __init__
also lack owners. Human inspection found LazyFile rendering at utils.py:146
and the FileError assignment at exceptions.py:273 feeding format_message
at 278. Shortening paths and replacing undecodable bytes affect UI text.

ItsDangerous encoding.py:28–38 handles ASCII conversion, padding, library
decoding and BadData. Only want_bytes appeared as an outgoing edge.
The consequences differ by caller. signer.py:230–232 returns false,
timed.py:113–115 leaves the timestamp unset and url_safe.py:37–39 wraps
the failure as BadPayload. No edge explains these differences.

Both smaller sets dropped the package export found by literal search
(Click __init__.py:69 and ItsDangerous __init__.py:5). File count measures
review volume only. The omission is visible against the independent input
list, unavailable to the receipt alone.

### Follow-up diagnostics

[Click analysis slice](rd110/file-error.json) retains writes in the 270s,
boundaries starting in the 260s or 270s and the gap count. The native
analyzer finds line 273 and both methods. It supplies no field-to-reader
link. Zero reported gaps cannot establish that relationship.

[Surface slices](rd110/surface.json) retain the seed names and importer
lists from rust-tspython-v1. Scanning 16 and 8 files from src returned
empty importer sets. Scanning the same packages from their package roots
identified both __init__.py imports. In native/src/surface.rs module_text
strips relative dots, so utils matches where click.utils does not. This
root sensitivity prevents interpreting empty output as evidence of absence.

### Baseline behavior and limits

In a separate read-only container install Lesscode's requirements-test.lock
with pip --require-hashes (one download timeout recovered on retry).
From each checkout run PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python -m
pytest -n 2 -o addopts="" -p no:cacheprovider -q with these selectors.

- Click tests/test_utils.py::test_filename_formatting
- ItsDangerous tests/test_itsdangerous/test_encoding.py::test_base64 and
  tests/test_itsdangerous/test_encoding.py::test_base64_bad

[Output](rd110/tests.txt) shows one and three passing cases. They check
filename conversion, round trips and malformed input. No full suites,
faults, later state reads or downstream error policies were tested.
Two manually chosen Python seeds, zero replacement trials or adoptions.
No compression, maintenance benefit or other language coverage inferred.
See the [gap analysis and next question](../../../.kiro/specs/responsibility-discovery/research.md).
