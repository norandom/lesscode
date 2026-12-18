set -eu
cd "$W/kit"
sed -e '1cfrom measure import *\nfrom compare import change' \
    -e 's/op,test=choose(l,x)/op,test=pair(x)\n    assert read(d\/"eligible")==sha(d\/"check")==read(d\/"frozen")["check"]/' \
    -e '/^    state,=/,+1c\    state=read(d/"frozen")["value"].encode()' \
    -e "s|(oracle(l)/'extra')|(d/'check')|; s/commit('public client'/commit('generated check'/" \
    "$Q/publication.py" > publication.py
sed -e '1cfrom measure import *' -e '/^value,=/cvalue=terminal(p.stdout+p.stderr).encode()' \
    "$Q/criterion.py" > criterion.py
