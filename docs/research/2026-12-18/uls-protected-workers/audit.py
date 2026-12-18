from hashlib import sha256
import json
from pathlib import Path

assert __debug__
attempts = set()
for lang in ['py', 'js']:
    chain = json.loads(Path('raw', lang + '-chain.json').read_text())
    runs = chain['runs']
    for label, item in runs.items():
        name = Path('raw', lang + '-' + label)
        metadata = json.loads(name.with_suffix('.json').read_text())
        assert all(item[key] == value for key, value in metadata.items())
        attempts.add(item['attempt'])
        assert item['status'] == int(label in ('refusal', 'alternative', 'retry'))
        assert sha256(name.with_suffix('.log').read_bytes()).hexdigest() == item['output']
        if 'events' in item:
            data = name.with_suffix('.events').read_bytes()
            assert sha256(data).hexdigest() == item['events']
            rows = [json.loads(row) for row in data.splitlines()]
            assert all(row['attempt'] == item['attempt'] for row in rows)
            assert [r['state'] for r in rows if r['kind'] == 'state'] == item['states']
    assert runs['survivor']['source'] == runs['refusal']['source'] == runs['alternative']['alternate']
    assert runs['baseline']['test'] == runs['survivor']['test']
    assert runs['reference']['test'] != runs['baseline']['test']
    assert len({runs[k]['test'] for k in runs if k not in ('baseline', 'survivor')}) == 1
    assert len({runs[k]['source'] for k in ('baseline', 'reference', 'alternative', 'repair', 'protected')}) == 1
    assert len({runs[k]['source'] for k in ('reference', 'refusal', 'retry')}) == 3
    assert runs['reference']['states'] == runs['repair']['states']
    assert runs['reference']['states'] != runs['alternative']['states'] == runs['refusal']['states']
    assert runs['alternative']['loaded'][0] != runs['reference']['loaded'][0]
    assert chain['first'] == runs['refusal']['attempt'] and chain['parent'] == runs['retry']['attempt']
    assert chain['wrong_parent'] == chain['wrong_origin'] == 'refused'
    assert chain['unresolved'] == 'withheld' and chain['repair'] == 'matched'
    print(lang, 'eight linked outcomes, first difference',
          next((i, a, b) for i, (a, b) in enumerate(zip(runs['reference']['states'], runs['refusal']['states'])) if a != b))
assert len(attempts) == 16
