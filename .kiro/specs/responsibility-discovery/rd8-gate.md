# RD8 · From a seed to a tested opportunity

Frozen 2026-12-12 after manual source inspection, before executing the
probe or editing a disposable copy. [Index](../../../docs/research/README.md)
and [R222](../../../docs/research/2026-12-12/05-flask-seeds.md).
The owner approved the combined v2.4.0 direction after [R221](../../../docs/research/2026-12-12/04-import-witnesses.md).
Keep the release, phase reviews and experiment outcomes separate.

Use Pallets Flask 3.1.2 at 2c1b30d0503cfb064f1cb252e6614a06915a362a,
all 65 Git Python files under src and tests, src as import root.
Supply only the tree, path and function per run. Never supply caller
locations, expected targets or a Python parser to discovery. Freeze
the expectations separately. The researcher has inspected the tree.

- helpers.py send_from_directory must find Flask.send_static_file and
  Blueprint.send_static_file at app.py:326 and blueprints.py:100, the
  package call in test_helpers.py:96, the export at __init__.py:24 and
  _prepare_send_file_kwargs at 573. Keep the external Werkzeug call
  at 572 separate and reject the docstring example at 544. Look for
  adjacent test calls to send_static_file including test_helpers.py:49
  and test_blueprints.py:239 as uncertain leads.
- helpers.py get_debug_flag must find app.py:628, cli.py:369 and 981,
  sansio/app.py:495 and test_helpers.py:346. Show the assignment to
  self.debug and possible reads in Flask.run at 653 and 654. Keep cli.py
  app.debug and self.debug distinct. Check whether test_cli.py:378 can
  be connected through current_app.debug. Report gaps without claiming
  alias identity. No promotion of unrelated names.

One run and one replay per seed, 120 seconds each outside setup, at most
100 files. Check ambiguous seed refusal. Reuse R221's locked Rust library
and guards. No production changes. Require every direct site and helper,
no false direct inclusions, and explicit unknowns. Keep indirect and state
coverage separate. Inspect the returned scope before testing a replacement.

## Conditional compression experiment

If both static callers are found, replace the identical static-serving
and cache-age methods in Flask and Blueprint with one shared private
mixin in helpers.py in a disposable copy. Both receive a filename and
derive max_age from configuration or an override. The route registration
and object lifetime differ. Keep both registrations, extension methods,
filenames, errors and response semantics unchanged. Compare against
keeping the original. No dependency additions. Do not adopt upstream.

Count the four original methods, their shared replacement including
class and typing support, all touched imports and class headers, both
unchanged registration statements, send_from_directory and its kwargs
helper, once each. Count physical lines including internal docs, executable
statements and decisions separately. Include any other changed code.
Require at least 10 and 10% fewer physical lines, fewer executable
statements and no extra decisions. Also report full changed-file deltas.
Run the same Flask helper, basic, blueprint and CLI test modules before
and after with pytest-xdist. Require no failures or added skips and a
detected fault bypassing the blueprint cache override. One candidate,
one fault, five minutes per arm. No claim about typing, introspection,
MRO compatibility or public API adoption. Stop if checks fail.

## RD9 amendment after RD8 and before further execution

2026-12-12 18:06 Europe/Berlin. RD8 recovered all five debug callers and
the two requested self.debug mentions. The static callers appeared only
as unknowns. Keep that failure. Native metrics conservatively mark a
qualified attribute spelling unsafe as an identifier. RD7 vetoes any
assignment starting with the receiver, even an unrelated subscript.

Test a separate direct-import suggestion for the exact seed and distinguish
writes to the named attribute from unrelated ones. Retain the resolver's
original unknowns and reject competing local names. Show same-suffix fields
on other receivers as ambiguous only. Recheck RD7 controls unchanged.
Repeat both seeds once plus one replay under the same budgets. Keep all
RD8 conditions. Arm setup may be corrected if missing distribution metadata
prevents an unchanged original test from running. Never omit that test.

## RD10 amendment after RD9 and before rerunning discovery

2026-12-12 18:07 Europe/Berlin. RD9 found both static methods and
adjacent tests but missed the direct package call. The nested import
at test_helpers.py:144 names flask.views yet binds only MethodView.
Test a narrower veto on what an import binds, including aliases. Keep
the previous controls, all seed expectations and budgets. Run both seeds
and one replay. Do not count this as an independent sample. No changes
to the candidate, scoring or behavioral checks.

## Assessment after RD10

[Results](../../../docs/research/2026-12-12/05-flask-seeds.md) support
**proceed for design review** of a bounded Python suggestion command.
Eight expected direct sites, one ambiguous seed refused, a detected
override fault, 283 unchanged checks on each side and 53 of 171 physical
lines removed in a manual trial. Indirect test and field links remain
tentative. No production authorization or upstream adoption.
