set -euo pipefail
export W="$F/migration"
export BASE="$HOME/.cache/lesscode/uls-effects-350-evidence/lesscode-core" AFTER="$F/bin/lesscode-core"
echo "94e4b186a7d32b4ab6f8878e5440aee8303946dcd951dc1e758721d7821e8aaf  $BASE" | sha256sum --check
echo "10822e1ca0be16c1230bd3e43f0a7f07b7f1fc2d7f47ef4a224fc4a86ad1cc48  $AFTER" | sha256sum --check
sed '/^awk .*protocol.md.*hashes/d
/compare.py" stage/a sed -i -e "/git(repo,\x27switch\x27/c\\        git(repo,\x27reset\x27,\x27--keep\x27,pub)" -e "/git(repo,\x27branch\x27/d" -e "s/\x27-q\x27,\x27stale\x27)/\x27-q\x27,stale)/" "$W/kit/matrix.py"
' "$Y/uls-group-a-readers/run.sh" > "$F/readers.sh"
bash "$F/readers.sh"
python3 - <<'PY'
import os,json,pathlib
v=json.loads((pathlib.Path(os.environ["W"])/"decisions.json").read_bytes())
assert v['pre_A']['all_changes']==v['pre_A']['accepts']==0
assert v['R341']['newly_refused']==60 and v['R341']['newly_accepted']==0
PY
