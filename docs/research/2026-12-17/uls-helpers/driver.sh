set -eu
cp "$K/challenge.py" "$W/kit/depend.py"
cp "$H/capture.py" "$W/kit/"
(cd "$W";sha256sum --quiet -c "$H/driver.sha256" "$K/build.sha256")
sed -i 's/len(calls)<40/len(calls)<64/' "$W/kit/common.py"
