"""R385 bounded foreground capture and verification; research apparatus only."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import secrets
import subprocess
import sys

READ = Path(__file__).parents[1] / 'uls-python-present-reader' / 'read.py'
NATIVE_SHA = 'ae3718fb6e56f4121ca848eb4e13f1bfe4f9acb9d1c6d6c4a8b1a4c55b54c5a8'
IMAGE = 'python:3.12-slim'
NODE = 'tests/test_more.py::SeekableTest::test_relative_seek'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(value, message):
    if not value:
        raise ValueError(message)


def load_reader():
    spec = importlib.util.spec_from_file_location('r380_reader', READ)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify(out, expect_record=None):
    manifest = json.loads((out / 'manifest.json').read_text())
    root = Path(manifest['root']).resolve(strict=True)
    require(root == (out / 'source').resolve(strict=True), 'root/mount mismatch')
    require(manifest['worker_root'] == '/trial/source', 'worker mount mismatch')
    require(manifest['native_binary_sha256'] == NATIVE_SHA, 'native binary differs')
    require(manifest['native_exit'] == 0 and manifest['test_exit'] == 0,
            'recorded process failed')
    require(manifest['test_nodeid'] == NODE, 'selected test differs')
    for name in ('native.json', 'worker.json', 'install-test.log'):
        require(sha(out / name) == manifest['artifact_sha256'][name],
                'artifact digest differs: ' + name)
    worker = json.loads((out / 'worker.json').read_text())
    require(worker['attempt_id'] == manifest['attempt_id'], 'worker attempt differs')
    require(worker['root'] == manifest['worker_root'], 'worker root differs')
    require(worker['nodeid'].endswith(NODE), 'worker test differs')
    require(isinstance(worker['worker_pid'], int) and worker['worker_pid'] > 0,
            'worker process missing')
    args = argparse.Namespace(root=root, native=out / 'native.json',
                              worker=out / 'worker.json', test_log=out / 'install-test.log')
    record = load_reader().derive(args)
    require(record['status'] == 'partial', 'reader status differs')
    record['open'].remove('execution-not-current')
    record['attempt_id'] = manifest['attempt_id']
    record['worker_pid'] = worker['worker_pid']
    record['container_image_id'] = manifest['container_image_id']
    record['source_mount'] = manifest['worker_root']
    if expect_record is not None:
        require(json.loads(expect_record.read_text()) == record,
                'record differs from verified attempt')
    return record


def capture(out, binary):
    root = (out / 'source').resolve(strict=True)
    require(root.parent == out.resolve(strict=True), 'source must be inside output')
    require(sha(binary) == NATIVE_SHA, 'native binary differs')
    attempt = secrets.token_hex(16)
    native_command = [str(binary), 'deconvolute', 'discover', '--lang', 'python',
                      '--root', str(root), '--source-root', 'more_itertools',
                      '--test-root', 'tests', '--reference', 'pyproject.toml',
                      '--file', 'more_itertools/more.py', '--function', 'relative_seek']
    native = subprocess.run(native_command, capture_output=True, timeout=60)
    (out / 'native.json').write_bytes(native.stdout)
    (out / 'native.stderr').write_bytes(native.stderr)
    require(native.returncode == 0, 'native command failed')
    image = subprocess.check_output(['docker', 'image', 'inspect', IMAGE,
                                     '--format', '{{.Id}}'], text=True).strip()
    script = ('python -m pip install --target /trial/pip --no-cache-dir '
              '--disable-pip-version-check pytest==8.3.4 pytest-xdist==3.6.1 '
              '&& cd /trial/source && python -m pytest ' + NODE +
              ' -p witness_plugin -n 2 -q')
    test_command = ['docker', 'run', '--rm', '--cpus=2', '--memory=1g',
                    '--user', f'{os.getuid()}:{os.getgid()}', '-v', f'{out}:/trial',
                    '-e', 'PYTHONPATH=/trial:/trial/pip', '-e', 'HOME=/tmp',
                    '-e', 'LESSCODE_ATTEMPT_ID=' + attempt, IMAGE, 'sh', '-c', script]
    test = subprocess.run(test_command, capture_output=True, timeout=240)
    (out / 'install-test.log').write_bytes(test.stdout + test.stderr)
    require(test.returncode == 0, 'selected test failed')
    witness = out / 'witness-source.json'
    require(witness.is_file(), 'worker witness missing')
    witness.rename(out / 'worker.json')
    manifest = {'schema': 'uls-run-v1', 'attempt_id': attempt,
                'root': str(root), 'worker_root': '/trial/source',
                'test_nodeid': NODE, 'native_exit': native.returncode,
                'test_exit': test.returncode, 'native_binary_sha256': sha(binary),
                'container_image_id': image, 'native_command': native_command,
                'test_command': test_command,
                'artifact_sha256': {n: sha(out / n) for n in
                                    ('native.json', 'worker.json', 'install-test.log')}}
    (out / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    record = verify(out)
    (out / 'record.json').write_text(json.dumps(record, indent=2) + '\n')
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['capture', 'verify'])
    parser.add_argument('--out', required=True, type=Path)
    parser.add_argument('--binary', type=Path)
    parser.add_argument('--expect-record', type=Path)
    args = parser.parse_args()
    try:
        out = args.out.resolve(strict=True)
        result = capture(out, args.binary) if args.action == 'capture' else verify(out, args.expect_record)
        print(json.dumps({'status': result['status'], 'attempt_id': result['attempt_id'],
                          'static': len(result['static_proposals']),
                          'executed': len(result['executed_calls']), 'open': result['open']}))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        print('refused: ' + str(exc), file=sys.stderr)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
