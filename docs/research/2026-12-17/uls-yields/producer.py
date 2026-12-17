"""A separate CPython profile hook. Only record the generator at this use."""
import dis
import json
import os
from pathlib import Path
import sys

site = str(Path("src/itsdangerous/serializer.py").resolve())
operations = []


def profile(frame, event, value):
    if event not in ("call", "return") or frame.f_code.co_filename != site:
        return
    line = frame.f_code.co_firstlineno
    if line == 330:
        if event == "call":
            reader = frame.f_locals["self"]
            operations.append(dict(keys=len(reader.secret_keys), fallback_count=len(reader.fallback_signers),
                                   yields=[]))
        else:
            operations[-1]["returned"] = dis.opname[frame.f_code.co_code[frame.f_lasti]] == "RETURN_VALUE"
    if line != 289 or event != "return" or value is None:
        return
    caller = frame.f_back
    if caller and caller.f_code.co_filename == site and caller.f_code.co_firstlineno == 330:
        cls = type(value)
        operations[-1]["yields"].append(dict(line=frame.f_lineno, caller=caller.f_lineno,
            instruction=dis.opname[frame.f_code.co_code[frame.f_lasti]],
            receiver=cls.__module__ + "." + cls.__qualname__, digest=value.digest_method.__name__,
            derivation=value.key_derivation))


def start():
    operations.clear()
    prior = sys.getprofile()
    sys.setprofile(profile)
    return prior


def finish(item, prior):
    sys.setprofile(prior)
    worker = os.environ["PYTEST_XDIST_WORKER"]
    key = os.environ["ATTEMPT"]
    with Path("/trial/records", key + "." + worker + ".yields").open("a") as out:
        print(json.dumps(dict(node=item.nodeid, attempt=key, worker=worker, operations=operations)), file=out)
