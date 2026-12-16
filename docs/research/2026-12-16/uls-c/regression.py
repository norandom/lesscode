from io import BytesIO

import pytest

from itsdangerous import BadSignature, Serializer


def test_bad_stream_is_consumed():
    stream = BytesIO(b"bad")
    with pytest.raises(BadSignature, match="found in value"):
        Serializer("fixture").load(stream)
    assert stream.tell() == 3
