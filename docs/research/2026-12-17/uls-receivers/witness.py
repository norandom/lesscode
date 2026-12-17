"""A worker-local pytest call record. Never store signing inputs or key material."""
import dis
import json
import os
from pathlib import Path
import sys
import pytest

records = []
site = str(Path("src/itsdangerous/serializer.py").resolve())


def name(cls):
    return cls.__module__ + "." + cls.__qualname__


def trace(frame, event, arg):
    if event != "call" or frame.f_code.co_filename != site or frame.f_code.co_firstlineno != 330:
        return
    reader = frame.f_locals["self"]
    parent = frame.f_back
    stream = parent.f_locals["f"] if parent.f_code.co_filename == site and parent.f_code.co_name == "load" else None
    configured = [name(reader.signer)]
    for opt in reader.fallback_signers:
        configured.append(name(reader.signer if isinstance(opt, dict) else opt[0] if isinstance(opt, tuple) else opt))
    row = dict(configured=configured, calls=[], cursor=stream.tell() if stream else None)
    records.append(row)
    instances.clear()
    keep.clear()

    def step(current, kind, value):
        if kind == "return":
            row["end"] = stream.tell() if stream else None
            row["exit"] = exit_kind(current, row)
        elif kind == "exception":
            row["exception"] = value[0].__name__
        return step

    return step


def exit_kind(frame, row):
    if dis.opname[frame.f_code.co_code[frame.f_lasti]] == "RETURN_VALUE":
        return "returned"
    return row.get("exception", "unknown")


def collect(frame, event, arg):
    if event != "call":
        return
    parent = frame.f_back
    if not parent or parent.f_code.co_filename != site or parent.f_lineno != 341 or frame.f_code.co_name != "unsign":
        return trace(frame, event, arg)
    receiver = frame.f_locals["self"]
    line, end, col, stop = list(parent.f_code.co_positions())[parent.f_lasti // 2]
    calls = records[-1]["calls"]
    key = id(receiver)
    slot = instances.setdefault(key, len(instances))
    keep.append(receiver)
    attempt = dict(receiver=name(type(receiver)), instance=slot, digest=receiver.digest_method.__name__,
                   derivation=receiver.key_derivation, span=[line, col, end, stop],
                   method=[str(Path(frame.f_code.co_filename).relative_to(Path.cwd())), frame.f_code.co_firstlineno])
    calls.append(attempt)

    def finish(current, kind, value):
        if kind == "exception":
            attempt["exception"] = value[0].__name__
        elif kind == "return":
            attempt["exit"] = exit_kind(current, attempt)
        return finish
    return finish


instances, keep = {}, []


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item):
    records.clear()
    keep.clear()
    instances.clear()
    previous = sys.gettrace()
    if os.environ["TRACE"] == "1":
        sys.settrace(collect)
    try:
        yield
    finally:
        sys.settrace(previous)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    result = yield
    if call.when == "call":
        worker = os.environ["PYTEST_XDIST_WORKER"]
        key = os.environ["ATTEMPT"]
        data = dict(attempt=key, worker=worker, node=item.nodeid, test=item.originalname,
                    result=result.get_result().outcome, loads=records)
        with Path("/trial/records", key + "." + worker).open("a") as out:
            print(json.dumps(data), file=out)


def pytest_runtest_logreport(report):
    if report.when == "call" and "PYTEST_XDIST_WORKER" not in os.environ:
        with Path("/trial/records", os.environ["ATTEMPT"] + ".pytest").open("a") as out:
            print(json.dumps([report.nodeid, report.outcome]), file=out)
