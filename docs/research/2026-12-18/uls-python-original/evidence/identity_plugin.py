import hashlib
import importlib
import json
from pathlib import Path

def pytest_runtest_call(item):
    module = importlib.import_module('more_itertools.more')
    path = Path(module.__file__).resolve()
    root = Path(item.config.rootpath).resolve()
    assert root in path.parents, (root, path)
    record = {'nodeid': item.nodeid, 'module': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}
    target = Path('/trial') / ('identity-' + root.name + '.json')
    target.write_text(json.dumps(record, indent=2) + '\n')
