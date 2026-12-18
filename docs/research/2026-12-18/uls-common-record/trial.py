from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json

base = Path('docs/research/2026-12-18')
here = base / 'uls-common-record'
sources = {
    'python': ('uls-binding-full/py-leads.json', 'more_itertools/more.py', 'tests/test_more.py', 'worker-source', {'native-incomplete', 'tooling-in-scope'}),
    'javascript': ('uls-binding-full/js-leads.json', 'index.js', 'test.js', 'esm-worker-load', {'native-incomplete', 'undefined-unchecked'}),
    'typescript': ('uls-alternatives/ts-leads.json', 'src/lib/Queue.ts', 'src/test/queueTest.ts', 'emitted-export-and-test', {'native-incomplete', 'alternative-priority-queue'}),
    'java': ('uls-java-component/leads.json', 'org/apache/commons/collections4/queue/CircularFifoQueue.java', 'org/apache/commons/collections4/queue/CircularFifoQueueTest.java', 'reviewed-ast-and-bytecode', {'native-incomplete', 'native-test-lead-missing', 'full-root-inventory-limit', 'original-change-control-unrun'}),
    'rust': ('uls-binding-full/rs-leads.json', 'src/array_string.rs', 'tests/tests.rs', 'changed-test-executable', {'native-incomplete', 'macro-token-gap', 'dual-role-source'}),
}

def read(path):
    return json.loads((base / path).read_text())

def digest(path):
    return sha256((base / path).read_bytes()).hexdigest()

loaded = {
    'python': read('uls-python-original/evidence/identity-base.json')['sha256'],
    'javascript': json.loads((base / 'uls-js-original/evidence/loader-events.jsonl').read_text().splitlines()[0])['sha256'],
    'typescript': (base / 'uls-ts-clean/evidence/baseline-hashes.txt').read_text().splitlines()[0].split()[0],
    'java': digest('uls-java-normalized/evidence/CircularFifoQueue.class'),
    'rust': (base / 'uls-rust-original/evidence/base-binary-hashes.txt').read_text().split()[0],
}

effects = {
    'python': ('uls-python-original/evidence/base-test.log', '1 passed', 'uls-python-original/evidence/control-test.log', '1 failed', 'source-mutation-detected'),
    'javascript': ('uls-js-original/evidence/base-test.log', '6 tests passed', 'uls-js-original/evidence/control-test.log', '5 tests failed', 'source-mutation-detected'),
    'typescript': ('uls-ts-clean/evidence/baseline-test.log', '6 passing', 'uls-ts-clean/evidence/control-test.log', '4 failing', 'export-swap-detected'),
    'java': ('uls-java-normalized/evidence/org.apache.commons.collections4.queue.CircularFifoQueueTest.txt', 'Tests run: 52, Failures: 0', None, None, 'not-run-original'),
    'rust': ('uls-rust-original/evidence/base-test.log', '1 passed', 'uls-rust-original/evidence/control-test.log', '1 failed', 'source-mutation-detected'),
}

def effect_row(lang):
    baseline, baseline_text, control, control_text, kind = effects[lang]
    return {'baseline': baseline, 'baseline_sha256': digest(baseline),
            'control': control, 'control_sha256': digest(control) if control else None,
            'kind': kind}

record = {'schema': 'uls-common-proto-1', 'status': 'partial', 'languages': {}}
for lang, (artifact, source, test, basis, gaps) in sources.items():
    raw = read(artifact)
    native = raw.get('output', raw)
    record['languages'][lang] = {
        'native_artifact': artifact,
        'native_artifact_sha256': digest(artifact),
        'native_snapshot': native['snapshot'],
        'native_complete': native['complete'],
        'native_candidate_count': len(native['declarations']),
        'native_leads': native['leads'],
        'source': {'path': source, 'sha256': native['files'][source]},
        'test': {'path': test, 'sha256': native['files'][test]},
        'binding_basis': basis,
        'loaded_identity': loaded[lang],
        'effect': effect_row(lang),
        'gaps': sorted(gaps),
        'status': 'partial',
    }

def validate(value):
    assert value['schema'] == 'uls-common-proto-1'
    assert value['status'] == 'partial'
    assert set(value['languages']) == set(sources)
    for lang, row in value['languages'].items():
        artifact, source, test, basis, gaps = sources[lang]
        native = read(artifact).get('output', read(artifact))
        assert row['native_artifact'] == artifact
        assert row['native_artifact_sha256'] == digest(artifact)
        assert row['native_snapshot'] == native['snapshot']
        assert row['native_complete'] is native['complete'] is False
        assert row['native_candidate_count'] == len(native['declarations'])
        assert row['native_leads'] == native['leads']
        assert row['source'] == {'path': source, 'sha256': native['files'][source]}
        assert row['test'] == {'path': test, 'sha256': native['files'][test]}
        assert source != test and row['source']['sha256'] != row['test']['sha256']
        assert any(d[0] == source and d[2] == row['source']['sha256'] for d in native['declarations'])
        assert row['binding_basis'] == basis
        assert row['loaded_identity'] == loaded[lang]
        assert row['effect'] == effect_row(lang)
        baseline, baseline_text, control, control_text, kind = effects[lang]
        assert baseline_text in (base / baseline).read_text()
        if control:
            assert control_text in (base / control).read_text()
        else:
            assert kind == 'not-run-original' and 'original-change-control-unrun' in gaps
        assert set(row['gaps']) == gaps
        assert row['status'] == 'partial'

validate(record)
(here / 'record.json').write_text(json.dumps(record, indent=2) + '\n')
mutations = [
    ('false-native-complete', 'python', 'native_complete', True),
    ('erase-java-missed-lead', 'java', 'gaps', sorted(sources['java'][4] - {'native-test-lead-missing'})),
    ('typescript-name-only', 'typescript', 'binding_basis', 'name-match'),
    ('javascript-changed-load', 'javascript', 'loaded_identity', '0' * 64),
    ('erase-rust-macro-gap', 'rust', 'gaps', sorted(sources['rust'][4] - {'macro-token-gap'})),
]
results = {}
for name, lang, field, replacement in mutations:
    changed = deepcopy(record)
    changed['languages'][lang][field] = replacement
    try:
        validate(changed)
        results[name] = 'accepted-incorrectly'
    except AssertionError:
        results[name] = 'refused'
    assert results[name] == 'refused', name
(here / 'controls.json').write_text(json.dumps(results, indent=2) + '\n')
print('baseline partial; five controls refused')
