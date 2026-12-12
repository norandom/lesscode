# R222 · Two Flask seeds recover eight direct calls and expose duplicate static serving

- Written 2026-12-12 at 18:10 Europe/Berlin. Execution from about 17:04 UTC
  (test setup) through 17:09:41 UTC (final checks), same day.
- Completed exploratory RD8–RD10, following [R221](04-import-witnesses.md).
  [Frozen checks and amendments](../../../.kiro/specs/responsibility-discovery/rd8-gate.md)
  address requirements 1–5. This is a new repository from the same
  organization. Manual inspection preceded the freeze. No blind evaluation.

## Decision and falsification

**Proceed to review of the [bounded design](../../../.kiro/specs/responsibility-discovery/design.md).**
The final Rust probe found the eight expected direct sites with no supplied
caller lines. The first two versions missed required links. A manual
candidate using the static callers met both removal floors and the targeted
behavioral checks. A missed direct site, unrelated direct match, undetected
override fault or insufficient reduction would defeat that conclusion.
No automatic rewrite, adoption, general effectiveness or release approval.

## Frozen population

[Pallets Flask 3.1.2](https://github.com/pallets/flask/tree/2c1b30d0503cfb064f1cb252e6614a06915a362a)
under BSD-3-Clause, clean before and after. The pin binds pyproject.toml and
uv.lock. Python 3.9+ uses Blinker, Click, ItsDangerous, Jinja2, MarkupSafe
and Werkzeug, plus importlib-metadata before Python 3.10. Optional async
and dotenv dependencies were present for tests. The [runtime list](rd114/baseline.txt)
also records pytest, xdist and their support. Build and research tools
are separate. No runtime addition to either project.

Use the [R220 container and locked Rust library](03-native-locations.md#frozen-inputs-and-replay)
at Lesscode 8232c1b and the [R221 mounts](04-import-witnesses.md#replay).
Generate flask.tree like [R219](02-located-discovery.md#frozen-inputs-and-method).
SHA-256 7abc29050e4588cabe052f1aa83cc93b4d43724f1c93ab82932d5d8d0d47125e.
24 src and 41 test Python paths. Excluded examples, non-Python files and
external libraries. Supplied Git inventory and clean source checkouts,
no test execution during discovery. No parser additions or solver.

## Discovery evidence

[Seed example](rd114/seed.rs) SHA-256
9a0c4e4d1e6dc88a8d65d045b50f69011d8a913231dd7228454ba370852dbdb5.
From /work/core with the locked libraries cached, execute these in order.

```sh
p=/research/rd114
for stage in build revise bound; do
    sh "$p/$stage.sh"
    program=revised
    if [ "$stage" = build ]; then program=seed; fi
    for name in send_from_directory get_debug_flag; do
        timeout 120 "/work/target/debug/examples/$program" flask flask/helpers.py "$name"
    done
done
```

Each stage replayed identically. Compare with [check.jq](rd114/check.jq)
using jq -s -f check.jq on each result file. The evaluator was written
after extraction against the frozen locations. Passing stream_with_context
instead refused three declarations with exit 2 on both the first and last
versions. Repeated runs are one sample per seed.

| Version | Static direct calls | Debug direct calls | Observation |
|---|---:|---:|---|
| [RD8](rd114/results.jsonl) | 0/3 | 5/5 | All three static callers appeared as unknowns. A matching attribute name makes the binding conservative in metrics.rs. |
| [RD9](rd114/revised.jsonl) | 2/3 | 5/5 | Direct import suggestions recovered the app and blueprint. The nested import of MethodView mentioned flask without binding it. |
| [RD10](rd114/bound.jsonl) | 3/3 | 5/5 | Checking what a nested import actually binds recovered the public test. RD7 controls still matched. |

The probe separated the Werkzeug delegate at 572 from Flask callers,
found _prepare_send_file_kwargs, and listed five indirect test leads
including the Blueprint override. It showed self.debug writes and mentions
including 653 and 654. current_app.debug remained an uncertain receiver.
These are syntax leads. The direct-import fallback is a suggestion
independent of the unchanged native resolver. No automatic completeness,
safe traversal, time scaling, test coverage or receiver identity inferred.

## Manual replacement and checks

Both static callers were visible in RD9. I manually inspected the two
matching cache-age methods and route registrations. Flask registers a
weak-reference callback. Blueprint registers a bound method. The duplicate
methods shared the same configuration, conversion, missing-folder error
and override policy. [Candidate](rd114/candidate.py) moved them to a private
mixin, kept both registrations and charged the class, imports, headers
and typing support. The probe did not generate the candidate.

Mount the source at /original read-only, rd114 at /probe read-only and use
a writable /trial working directory in python:3.12-slim as in R218. Set
PYTHONPATH=src and PYTHONDONTWRITEBYTECODE=1. The first [baseline](rd114/setup-failure.txt)
lacked distribution metadata. Installing the same checkout without extra
dependencies fixed test_get_version. [Setup](rd114/baseline.sh) includes
the correction. Python 3.12.16 imported /trial/src/flask.

```sh
sh /probe/baseline.sh
python /probe/candidate.py
sh /probe/suite.sh
python /probe/count.py
sed -i 's/max_age = self.get_send_file_max_age(filename)/max_age = current_app.get_send_file_max_age(filename)/' src/flask/helpers.py
timeout 300 python -m pytest -n 4 -p no:cacheprovider -q tests/test_blueprints.py::test_default_static_max_age
```

[Original](rd114/baseline.txt) and [candidate](rd114/candidate.txt) each
passed 283 cases in four unchanged modules. The extra True records shared
method identity. The [fault](rd114/fault.txt) gave 3600 instead of 100 and
failed as intended. The measurement used the unfaulted copy, with SHA-256
of all three changed files matched after restoring the injected fault.

| [Counted scope](rd114/count.py) | Original | Candidate |
|---|---:|---:|
| Physical lines | 171 | 118 |
| Standalone string lines included above | 88 | 55 |
| Statements excluding standalone strings | 44 | 32 |
| Decisions | 9 | 6 |
| All physical lines in the three changed files | 2,305 | 2,250 |

[Counts](rd114/counts.jsonl) use inclusive line unions, Python statement
nodes and if, conditional expression, for, while, handler and extra Boolean
operands. Net 53 lines (31.0%) including 33 string lines. Excluding those
strings, 83 lines became 63. Unchanged tests add zero production lines.
Research apparatus is retained separately under rd114.

Joint native measure-scope on both sides used the released R218 core
with --lang python, root src, and repeated --file for flask/app.py,
flask/blueprints.py, flask/helpers.py and flask/sansio/blueprints.py.
[Before](rd114/before.json) and [after](rd114/after.json) preserve totals
and static method edges. These name counts do not measure reduction.

## Limits and next decision

The candidate changes method ownership and the inheritance hierarchy.
Type checking, documentation generation, subclass introspection and
complete upstream suites were outside the declared boundary. Keep the
original upstream. One successful manual comparison says nothing about
the frequency of useful replacements. The scan read supplied clean trees,
and its module keys drop src/. Production inventory validation, reliable
path mapping and a packaged CLI still require implementation and review.
