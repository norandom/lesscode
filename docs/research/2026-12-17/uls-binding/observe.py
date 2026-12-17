"""Observe the four selected calls, retaining their caller's instruction positions."""
import io
import json
from pathlib import Path
import sys
import itsdangerous.serializer as module
import providers

site = module.Serializer
load, loads = site.load.__code__, site.loads.__code__


def observe(signer, valid):
    serializer = site("fixture", signer=signer)
    data = serializer.dumps(7).encode() if valid else b"bad"
    stream = io.BytesIO(data)
    events = []

    def profile(frame, event, arg):
        if event == "c_return" and frame.f_code is load and arg.__self__ is stream:
            target = ["BytesIO", arg.__name__]
        elif event == "call" and frame.f_back.f_code in (load, loads):
            code = frame.f_code
            if code.co_name not in {"loads", "want_bytes", "unsign"}:
                return
            target = [str(Path(code.co_filename).relative_to(Path.cwd())), code.co_firstlineno]
            frame = frame.f_back
        else:
            return
        line, end, col, stop = list(frame.f_code.co_positions())[frame.f_lasti // 2]
        path = str(Path(frame.f_code.co_filename).relative_to(Path.cwd()))
        events.append([[path, line, col, end, stop], target, stream.tell()])

    start = stream.tell()
    sys.setprofile(profile)
    try:
        value = serializer.load(stream)
    except Exception as error:
        result = [type(error).__name__, str(error)]
    else:
        result = ["return", value]
    finally:
        sys.setprofile(None)
    return dict(data=data.hex(), start=start, events=events, result=result, cursor=stream.tell())


cases = [observe(module.Signer, True), observe(module.Signer, False), observe(providers.Other, False)]
setattr(module, sys.argv[2], providers.want_bytes)
cases.append(observe(module.Signer, False))
print(json.dumps(dict(attempt=sys.argv[1], cases=cases)))
