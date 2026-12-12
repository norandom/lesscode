set -eu
timeout 300 python -m pytest -n 4 -q -p no:cacheprovider tests/test_helpers.py tests/test_basic.py tests/test_blueprints.py tests/test_cli.py
