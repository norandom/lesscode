"""Bounded R380 present-tree reader; research apparatus only."""
import argparse
import hashlib
import json
from pathlib import Path
import sys


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def derive(args):
    root = args.root.resolve(strict=True)
    native = json.loads(args.native.read_text())
    worker = json.loads(args.worker.read_text())
    require(native['complete'] is False and native['review_required'] is True,
            'native scope is not partial')
    files = native['inventory']['files']
    for relative, meta in files.items():
        path = (root / relative).resolve(strict=True)
        require(path.is_relative_to(root) and path.is_file(), 'inventory path escapes root')
        require(sha(path) == meta['sha256'], 'present file differs: ' + relative)
    source = Path(worker['source']).relative_to(worker['root']).as_posix()
    test = Path(worker['test']).relative_to(worker['root']).as_posix()
    seed = native['seed']
    require(source == seed['file'] and source in files and test in files,
            'worker paths do not match native scope')
    require(worker['source_sha256'] == files[source]['sha256'],
            'worker source differs')
    require(worker['test_sha256'] == files[test]['sha256'], 'worker test differs')
    proposals = native['leads']['receiver_tests']
    require(len(proposals) == 5 and all(p['file'] == test and
            p['spelling'].endswith('.' + seed['spelling']) for p in proposals),
            'native proposals differ')
    wanted = source.removesuffix('.py').replace('/', '.') + '.' + seed['owner']
    calls = worker['calls']
    require(len(calls) == 5 and all(c['code_file'] == worker['source'] and
            c['code_first_line'] == seed['line'] and c['receiver_type'] == wanted
            for c in calls), 'worker frames differ')
    require('1 passed' in args.test_log.read_text(), 'test did not pass')
    return {
        'schema': 'uls-shared-v2', 'status': 'partial', 'language': 'python',
        'snapshot': native['snapshot'], 'source': {'path': source, 'sha256': files[source]['sha256']},
        'test': {'path': test, 'sha256': files[test]['sha256']},
        'native_sha256': sha(args.native), 'worker_sha256': sha(args.worker),
        'test_log_sha256': sha(args.test_log), 'static_proposals': proposals,
        'executed_calls': calls, 'test_result': 'passed',
        'open': ['native-incomplete', 'observer-scope-incomplete', 'execution-not-current']
    }


def main():
    parser = argparse.ArgumentParser()
    for flag in ('root', 'native', 'worker', 'test-log'):
        parser.add_argument('--' + flag, required=True, type=Path)
    parser.add_argument('--expect-record', type=Path)
    args = parser.parse_args()
    try:
        record = derive(args)
        if args.expect_record:
            require(json.loads(args.expect_record.read_text()) == record,
                    'record differs from present evidence')
        print(json.dumps(record, indent=2, sort_keys=True))
    except (ValueError, KeyError, OSError) as exc:
        print('refused: ' + str(exc), file=sys.stderr)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
