import io
import sys
from itsdangerous import Serializer, Signer


def want_bytes(value):
    raise AssertionError("unrelated namesake")


class Other(Signer):
    def unsign(self, signed_value):
        return b'7'


def observe(signer, valid=False):
    serializer = Serializer("fixture", signer=signer)
    stream = io.BytesIO(serializer.dumps(7).encode() if valid else b"bad")

    def calls(frame, event, arg):
        code = frame.f_code
        if event == "call" and code.co_name in {"unsign", "want_bytes", "loads"}:
            print(code.co_filename.split("/")[-1], code.co_firstlineno,
                  code.co_name, stream.tell(), file=sys.stderr)

    print("start", stream.tell(), len(stream.getvalue()))
    if sys.argv[2] == "trace":
        sys.setprofile(calls)
    try:
        result = serializer.load(stream)
    except Exception as error:
        print(type(error).__name__, str(error))
    else:
        print("return", result)
    finally:
        sys.setprofile(None)
    print("cursor", stream.tell())


observe(Signer, True)
observe(Signer)
if sys.argv[1] == "challenge":
    observe(Other)
