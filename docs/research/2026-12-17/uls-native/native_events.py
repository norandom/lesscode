import os,builtins,json,sys,hashlib
from pathlib import Path
import pytest

worker=os.getenv('PYTEST_XDIST_WORKER')
active=False
def mark(*args):
    if active:
        with open(os.environ['TRACE'],'a') as f:
            print(json.dumps([os.environ['ATTEMPT'],os.getpid(),worker,*args]),file=f)
if worker:
    builtins._uls=mark

@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    global active
    active=True
    for name in [item.module.__name__,'itsdangerous.serializer','itsdangerous.encoding']:
        p=Path(sys.modules[name].__file__).resolve()
        mark('module',str(p.relative_to(Path.cwd())),hashlib.sha256(p.read_bytes()).hexdigest())
    try:
        yield
    finally:
        active=False
