set -eu
K="$F" bash "$F/setup.sh"
patch -s -p1 -d "$W/source" < "$D/native.patch"
patch -s -p1 -d "$W/source" < "$T/selection.patch"
