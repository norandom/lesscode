set -eu
cd "$W"
mkdir -p previous licenses
tar xf "$N/records.tar.xz" -C previous --wildcards 'logs/js/*/events' 'logs/ts/*/events' 'logs/py/*/ordered' 'logs/java/*/ordered' 'logs/rs/*/ordered'
tar xf "$L/uls-c/inputs.tar.xz" -C licenses --wildcards 'frozen/*/base/LICENSE*' 'frozen/*/base/NOTICE*'
cp kit/{runner.sh,filters.py} logs/
cp source/native/src/pins.json logs/
