"""pytest plugin. Only active in an xdist worker, with assertion rewriting off."""
from importlib.machinery import SourceFileLoader
from pathlib import Path
import hashlib, json, os, sys
import pytest

root = Path.cwd()
worker = os.getenv('PYTEST_XDIST_WORKER')
original = SourceFileLoader.get_code


def emit(*values):
    with open(os.environ['TRACE']+'.'+str(os.getpid()), 'a') as f:
        print(json.dumps([os.environ['ATTEMPT'],os.getpid(),worker,*values]),file=f)


def code(loader, name):
    path = Path(loader.path).resolve()
    if not path.is_relative_to(root):
        return original(loader, name)
    data = loader.get_data(str(path))
    emit('load',str(path.relative_to(root)),hashlib.sha256(data).hexdigest())
    return loader.source_to_code(data, str(path))


if worker:
    SourceFileLoader.get_code = code


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    if not worker:
        yield
        return
    emit('test',item.nodeid)
    stream = None

    def trace(frame, event, arg):
        nonlocal stream
        name = frame.f_code.co_name
        file = Path(frame.f_code.co_filename)
        if not file.is_relative_to(root):
            return
        if event == 'call' and file.name == 'serializer.py':
            if name == 'load':
                stream = frame.f_locals['f']
                emit('load-call',stream.tell())
            if name == 'loads' and stream:
                emit('loads',stream.tell(),repr(frame.f_locals['s']))
        if event == 'call' and file.name == 'encoding.py' and name == 'want_bytes':
            parent = frame.f_back
            emit('want',parent.f_code.co_name,parent.f_lineno,repr(frame.f_locals['s']))
        if event == 'exception' and name == 'load' and stream:
            emit('error',arg[0].__name__,stream.tell())
        return trace

    previous = sys.gettrace()
    sys.settrace(trace)
    try:
        yield
    finally:
        sys.settrace(previous)
        emit('end',stream.tell() if stream else None)
