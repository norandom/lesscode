"""Frozen offline source edits. Never loaded by the generator."""
from pathlib import Path

REPAIR = Path('model/src/repair.rs')
ADAPTER = Path('tools/guide-optimizer/src/adapter.rs')
EDITS = {
    'equivalent': (REPAIR, 'attempts.len() > repairs', 'repairs < attempts.len()'),
    'refusal': (REPAIR, 'attempts.len() > repairs || reply.stop == Stop::Refused', 'attempts.len() > repairs'),
    'cutoff': (REPAIR, '|| reply.stop == Stop::Refused', '|| matches!(reply.stop, Stop::Refused | Stop::CutOff)'),
    'limit': (REPAIR, 'attempts.len() > repairs', 'attempts.len() >= repairs'),
    'error_history': (REPAIR, 'return Outcome::Failed { error, attempts }', 'return Outcome::Failed { error, attempts: Vec::new() }'),
    'first_admitted': (ADAPTER, '"first_admitted": calls[0]["admitted"]', '"first_admitted": calls.last().unwrap()["admitted"]'),
    'output_tokens': (ADAPTER, '"output_tokens": tokens.1, "stop_reason": calls', '"output_tokens": attempts.last().map_or(0, |a| a.output_tokens), "stop_reason": calls'),
}
