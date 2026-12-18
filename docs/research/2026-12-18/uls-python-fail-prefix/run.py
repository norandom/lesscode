"""Bounded research capture of the original Python base and cursor fault."""
import hashlib
import json
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PRIOR = HERE.parent / "uls-python-attempt-reader"
OUT = Path('/home/mc/.cache/lesscode/uls-python-fail-prefix-312')
BINARY = Path('/home/mc/.cache/lesscode/uls-native-python-edge-288-evidence/core')
ARCHIVE_SHA = '5482bfef7849c25dc3c6dd53a6173ae4795da2a41a80faea6700d9f5846c5da6'
BINARY_SHA = 'ae3718fb6e56f4121ca848eb4e13f1bfe4f9acb9d1c6d6c4a8b1a4c55b54c5a8'
SOURCE_SHA = '4933aa2a6d31d4b05739c45388546ac791d39feb5e4b278f4ff128234d03072c'
TEST_SHA = '25ff3da26039fa99b2b859f35b5105fd378b58d6289c56d8afb90fc5f63e4a3b'
NODE = 'tests/test_more.py::SeekableTest::test_relative_seek'
IMAGE_ID = 'sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(ok, message):
    if not ok:
        raise ValueError(message)


def command(args, stdout):
    p = subprocess.run(args, capture_output=True, timeout=300)
    stdout.write_bytes(p.stdout)
    stdout.with_suffix(stdout.suffix + '.stderr').write_bytes(p.stderr)
    require(p.returncode == 0, f'command exit {p.returncode}: {args}')
    return p.returncode


def setup():
    require(OUT.resolve().parent == Path('/home/mc/.cache/lesscode'), 'scratch root')
    require(sha(OUT / 'source.tar.gz') == ARCHIVE_SHA, 'archive digest')
    require(sha(BINARY) == BINARY_SHA, 'native binary digest')
    require(subprocess.check_output(['docker', 'image', 'inspect', 'python:3.12-slim', '--format', '{{.Id}}'], text=True).strip() == IMAGE_ID, 'image ID')
    extracted = OUT / 'extracted'
    extracted.mkdir()
    command(['tar', '-xzf', str(OUT / 'source.tar.gz'), '-C', str(extracted), '--strip-components=1'], OUT / 'extract.log')
    for side in ('base', 'step'):
        shutil.copytree(extracted, OUT / side)
        require(sha(OUT / side / 'more_itertools/more.py') == SOURCE_SHA, 'original source')
        require(sha(OUT / side / 'tests/test_more.py') == TEST_SHA, 'original test')
    source = OUT / 'step/more_itertools/more.py'
    old = 'self.seek(max(self._index + count, 0))'
    new = 'self.seek(min(self._index + count, 0))'
    content = source.read_text()
    require(content.count(old) == 1, 'fault site')
    source.write_text(content.replace(old, new))
    require(sha(source) != SOURCE_SHA, 'fault source identity')
    shutil.copyfile(PRIOR / 'witness_plugin.py', OUT / 'witness_plugin.py')
    return sha(source)


def capture(attempt, fault_sha):
    manifest = {'schema': 'uls-paired-run-v1', 'attempt_id': attempt,
                'archive_sha256': ARCHIVE_SHA, 'native_binary_sha256': BINARY_SHA,
                'container_image_id': IMAGE_ID, 'test_nodeid': NODE,
                'source_sha256': {'base': SOURCE_SHA, 'step': fault_sha},
                'test_sha256': TEST_SHA, 'commands': {}, 'exits': {}}
    for side in ('base', 'step'):
        root = OUT / side
        args = [str(BINARY), 'deconvolute', 'discover', '--lang', 'python',
                '--root', str(root), '--source-root', 'more_itertools',
                '--test-root', 'tests', '--reference', 'pyproject.toml',
                '--file', 'more_itertools/more.py', '--function', 'relative_seek']
        manifest['commands'][f'native-{side}'] = args
        manifest['exits'][f'native-{side}'] = command(args, OUT / f'native-{side}.json')
    script = ('python -m pip install --target /trial/pip --no-cache-dir '
              '--disable-pip-version-check pytest==8.3.4 pytest-xdist==3.6.1 '
              '> /trial/install.log 2>&1 || exit 20\n'
              'cd /trial/base && python -m pytest ' + NODE +
              ' -p witness_plugin -n 2 -q > /trial/base.log 2>&1\n'
              'echo $? > /trial/base.exit\n'
              'cd /trial/step && python -m pytest ' + NODE +
              ' -p witness_plugin -n 2 -q > /trial/step.log 2>&1\n'
              'echo $? > /trial/step.exit\n')
    args = ['docker', 'run', '--rm', '--cpus=2', '--memory=1g',
            '--user', f'{os.getuid()}:{os.getgid()}', '-v', f'{OUT}:/trial',
            '-e', 'PYTHONPATH=/trial:/trial/pip', '-e', 'HOME=/tmp',
            '-e', 'LESSCODE_ATTEMPT_ID=' + attempt, 'python:3.12-slim',
            'sh', '-c', script]
    manifest['commands']['tests'] = args
    manifest['exits']['container'] = command(args, OUT / 'container.log')
    manifest['exits']['base'] = int((OUT / 'base.exit').read_text())
    manifest['exits']['step'] = int((OUT / 'step.exit').read_text())
    for side in ('base', 'step'):
        (OUT / f'witness-{side}.json').rename(OUT / f'worker-{side}.json')
    manifest['artifact_sha256'] = {name: sha(OUT / name) for name in
        ('native-base.json', 'native-step.json', 'worker-base.json',
         'worker-step.json', 'base.log', 'step.log', 'install.log')}
    (OUT / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
    return manifest


def verify(manifest, workers=None, candidate=None):
    require(manifest['schema'] == 'uls-paired-run-v1', 'manifest schema')
    require(manifest['archive_sha256'] == ARCHIVE_SHA and manifest['native_binary_sha256'] == BINARY_SHA, 'input identity')
    require(manifest['container_image_id'] == IMAGE_ID and manifest['test_nodeid'] == NODE, 'tool/test identity')
    require(manifest['exits']['container'] == manifest['exits']['base'] == 0 and manifest['exits']['step'] != 0, 'test exits')
    require('1 passed' in (OUT / 'base.log').read_text(), 'base public pass')
    step_log = (OUT / 'step.log').read_text()
    require('1 failed' in step_log and 'AssertionError: \'0\' != \'2\'' in step_log, 'step public fault')
    for name, digest in manifest['artifact_sha256'].items():
        require(sha(OUT / name) == digest, 'artifact digest: ' + name)
    if workers is None:
        workers = {s: json.loads((OUT / f'worker-{s}.json').read_text()) for s in ('base', 'step')}
    sides = {}
    for side in ('base', 'step'):
        root = OUT / side
        native = json.loads((OUT / f'native-{side}.json').read_text())
        worker = workers[side]
        source = root / 'more_itertools/more.py'
        test = root / 'tests/test_more.py'
        require(sha(source) == manifest['source_sha256'][side] == worker['source_sha256'] == native['inventory']['files']['more_itertools/more.py']['sha256'], 'source identity: ' + side)
        require(sha(test) == manifest['test_sha256'] == worker['test_sha256'] == native['inventory']['files']['tests/test_more.py']['sha256'], 'test identity: ' + side)
        require(worker['attempt_id'] == manifest['attempt_id'], 'attempt ID: ' + side)
        require(worker['root'] == '/trial/' + side and worker['source'] == '/trial/' + side + '/more_itertools/more.py', 'worker root: ' + side)
        require(worker['nodeid'] == NODE and worker['worker_pid'] > 0, 'worker test: ' + side)
        require(len(worker['calls']) == (5 if side == 'base' else 1) and all(c['code_file'] == worker['source'] and c['code_first_line'] == native['seed']['line'] for c in worker['calls']), 'executed frames: ' + side)
        require(len(native['leads']['receiver_tests']) == 5 and native['complete'] is False, 'native proposals: ' + side)
        sides[side] = {'source': {'more_itertools/more.py': worker['source_sha256'],
                                  'tests/test_more.py': worker['test_sha256']},
                       'test': None, 'calls': None, 'references': []}
    made = {'schema': 'uls-shared-v2', 'language': 'python',
            'run': manifest['attempt_id'], 'status': 'partial', 'sides': sides,
            'open': [{'side': s, 'kind': kind} for s in ('base', 'step') for kind in
                     ('native-incomplete', 'ordered-effects-missing', 'loaded-artifacts-missing', 'ordinary-test-digest-missing')] +
                    [{'side': 'step', 'kind': 'failed-public-test'},
                     {'side': 'step', 'kind': 'unexecuted-native-sites'},
                     {'side': 'step', 'kind': 'protected-repair-missing'}]}
    if candidate is not None:
        require(candidate == made, 'candidate mismatch')
    return made


def main():
    try:
        fault_sha = setup()
        attempt = secrets.token_hex(16)
        manifest = capture(attempt, fault_sha)
        made = verify(manifest)
        (OUT / 'candidate.json').write_text(json.dumps(made, indent=2) + '\n')
        print(json.dumps({'attempt': attempt, 'status': made['status'],
                          'open': len(made['open']), 'base_exit': manifest['exits']['base'],
                          'step_exit': manifest['exits']['step']}))
    except (ValueError, KeyError, OSError, subprocess.SubprocessError) as exc:
        print('stopped: ' + str(exc), file=sys.stderr)
        return 3
    return 0


if __name__ == '__main__':
    sys.exit(main())
