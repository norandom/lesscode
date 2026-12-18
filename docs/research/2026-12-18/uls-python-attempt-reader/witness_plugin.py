import hashlib
import importlib
import json
import os
from pathlib import Path
import sys

active = {}
record = None

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def profile(frame, event, arg):
    if frame.f_code.co_name != 'relative_seek' or frame.f_globals.get('__name__') != 'more_itertools.more':
        return
    if event == 'call':
        self = frame.f_locals.get('self')
        row = {
            'code_file': str(Path(frame.f_code.co_filename).resolve()),
            'code_first_line': frame.f_code.co_firstlineno,
            'receiver_type': type(self).__module__ + '.' + type(self).__qualname__,
            'count': frame.f_locals.get('count'),
            'entry_index': getattr(self, '_index', None),
            'entry_cache_len': len(getattr(self, '_cache', ())),
        }
        active[id(frame)] = row
        record['calls'].append(row)
    elif event == 'return':
        row = active.pop(id(frame), None)
        if row is not None:
            self = frame.f_locals.get('self')
            row['return_index'] = getattr(self, '_index', None)
            row['return_cache_len'] = len(getattr(self, '_cache', ()))

def pytest_runtest_call(item):
    global record
    module = importlib.import_module('more_itertools.more')
    source = Path(module.__file__).resolve()
    root = Path(item.config.rootpath).resolve()
    assert root in source.parents, (root, source)
    test = Path(item.location[0]).resolve()
    assert root in test.parents, (root, test)
    record = {'nodeid': item.nodeid, 'root': str(root), 'source': str(source),
              'source_sha256': digest(source), 'test': str(test),
              'test_sha256': digest(test), 'calls': [],
              'attempt_id': os.environ['LESSCODE_ATTEMPT_ID'],
              'worker_pid': os.getpid()}
    sys.setprofile(profile)

def pytest_runtest_teardown(item, nextitem):
    sys.setprofile(None)
    root = Path(item.config.rootpath).resolve()
    assert record is not None and record['root'] == str(root)
    (Path('/trial') / ('witness-' + root.name + '.json')).write_text(json.dumps(record, indent=2) + '\n')
