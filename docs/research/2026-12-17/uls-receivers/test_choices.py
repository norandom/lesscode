from io import BytesIO
import pytest
from itsdangerous import BadSignature, Serializer
from providers import Other


@pytest.mark.parametrize("valid,fallback", [(True, True), (False, True), (False, False)],
                         ids=["signed", "alternate", "invalid"])
def test_choice(valid, fallback):
    reader = Serializer("fixture", fallback_signers=[Other] if fallback else [])
    stream = BytesIO(reader.dumps(7).encode() if valid else b"bad")
    if valid or fallback:
        assert reader.load(stream) == 7
    else:
        with pytest.raises(BadSignature, match="found in value"):
            reader.load(stream)
