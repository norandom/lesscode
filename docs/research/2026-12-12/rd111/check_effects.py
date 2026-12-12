"""Additional observations on the original trees only."""
import pytest
import click
import itsdangerous as its
from werkzeug import wsgi
from werkzeug.exceptions import SecurityError


def test_later_display():
    error = click.FileError("bad\udcff", hint="read failed")
    assert error.ui_filename == "bad\ufffd"
    assert "bad\ufffd" in error.format_message()


def test_decode_outcomes():
    assert its.Signer("sample").verify_signature(b"value", b"12345") is False
    with pytest.raises(its.BadPayload) as caught:
        its.URLSafeSerializer("sample").load_payload(b"12345")
    assert isinstance(caught.value.original_error, its.BadData)
    signer = its.TimestampSigner("sample")
    signed = its.Signer.sign(signer, b"value.12345")
    with pytest.raises(its.BadTimeSignature, match="Malformed timestamp"):
        signer.unsign(signed)


def test_wrapper():
    env = {"wsgi.url_scheme": "https", "HTTP_HOST": "example.org:443"}
    assert wsgi.get_host(env) == "example.org"
    with pytest.raises(SecurityError):
        wsgi.get_host(env, trusted_hosts=["other.example"])
