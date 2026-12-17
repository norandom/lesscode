# Test selection before running the candidate

The [admission integration test](../../../../native/tests/driver_admission.rs)
expects exactly four shipped packs at line 65. Keep the unmodified
assertion and report its expected failure as a migration obligation.
The driver tree and registry tests and remaining admission tests must
still pass. The [real controls](controls.json) independently check
the guard, throw and false guard against upstream JS. No migration
or further native change is permitted by a passing subset.
