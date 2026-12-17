set -eu
cd "$W/kit"
sed -i '/^def transfer():/,/^def interrupted():/{ /^def interrupted():/!d; }
s/^    commit(tree, key)$/    if key != "stale": commit(tree, key)/
s/^    transfer()$/    recheck()/' live.py
sed -i '/^def interrupted():/e cat '"$K"'/fresh.py' live.py
sed -i 's/"none", "copy-first", "copy-repair", "revoked"/"none", "revoked"/
s/rc = int(key != "copy-repair")/rc = 1/
/^assert not remaining, remaining/e cat '"$K"'/inspect_fresh.py' audit.py
