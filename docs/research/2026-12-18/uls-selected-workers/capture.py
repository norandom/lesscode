"""Worker observation at the original call and its internal seek."""
import hashlib
import json
import os
from pathlib import Path
import sys

active = set()
out = Path(os.environ["EVENTS"])


def identify(frame):
    path = Path(frame.f_code.co_filename).resolve()
    return [str(path.relative_to(Path.cwd())), hashlib.sha256(path.read_bytes()).hexdigest()]


def emit(row):
    with out.open("a") as stream:
        print(json.dumps(dict(row, attempt=os.environ["ATTEMPT"], pid=os.getpid())), file=stream)


def trace(frame, event, arg):
    name = frame.f_code.co_name
    if name not in ("relative_seek", "seek") or event not in ("call", "return"):
        return
    parent = frame.f_back
    if name == "relative_seek":
        if parent.f_code.co_name != "test_relative_seek":
            return
        if event == "call":
            active.add(id(frame))
            emit(dict(kind="call", source=identify(frame), test=identify(parent),
                      caller=parent.f_lineno, definition=frame.f_code.co_firstlineno,
                      argument=frame.f_locals["count"]))
        else:
            active.remove(id(frame))
    elif id(parent) not in active:
        return
    receiver = frame.f_locals["self"]
    emit(dict(kind="state", event=[name, event], line=frame.f_lineno,
              state=[receiver._index, len(receiver._cache), frame.f_locals.get("index")]))


def pytest_runtest_call(item):
    emit(dict(kind="test", node=item.nodeid, worker=os.environ["PYTEST_XDIST_WORKER"]))
    sys.setprofile(trace)


def pytest_runtest_teardown(item, nextitem):
    sys.setprofile(None)
    emit(dict(kind="end", node=item.nodeid))
