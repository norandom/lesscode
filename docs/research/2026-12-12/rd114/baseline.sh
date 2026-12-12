set -eu
cp -r /original/. /trial/
python -m pip install -q --disable-pip-version-check --timeout 45 pytest==8.4.1 pytest-xdist==3.8.0 asgiref==3.9.1 python-dotenv==1.1.1 blinker==1.9.0 click==8.2.1 itsdangerous==2.2.0 jinja2==3.1.6 markupsafe==3.0.2 werkzeug==3.1.3
python -m pip install --no-deps --disable-pip-version-check -q .
python -m pip freeze
sh /probe/suite.sh
