"""Resume the same partial result with the actual prior ledger row."""
from readers import *
assert ledger.read_bytes()==b'{"date":"2026-12-19","result":"accepted"}\n'
(result/'placeholder.ledger').write_bytes(ledger.read_bytes())
ledger.unlink()
partial()
final()
