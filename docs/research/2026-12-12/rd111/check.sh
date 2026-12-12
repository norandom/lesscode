set -eu
export PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=/lab/click/src:/lab/itsdangerous/src:/lab/werkzeug/src
python -m pip install --disable-pip-version-check -q --require-hashes -r /test.lock
python -m pip install --disable-pip-version-check -q MarkupSafe==3.0.2 ephemeral-port-reserve==1.1.4 pytest-timeout==2.3.1
python -m pytest -n 2 -c /dev/null -p no:cacheprovider -q \
  /lab/click/tests/test_utils.py::test_filename_formatting \
  /lab/itsdangerous/tests/test_itsdangerous/test_encoding.py::test_base64 \
  /lab/itsdangerous/tests/test_itsdangerous/test_encoding.py::test_base64_bad \
  /lab/werkzeug/tests/sansio/test_utils.py::test_get_host \
  /probe/check_effects.py
