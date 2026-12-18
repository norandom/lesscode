set -eu
cd "$W"
test ! -e oracle
test -e logs/java/derive.out
sha256sum tools/core kit/{freeze,measure,common}.py logs/*/{start,derive}.out logs/*/{one,two}.out logs/*/{check,frozen} > frozen.sha256
tar cJf "$K/frozen.tar.xz" frozen.sha256 freeze.log logs
cp frozen.sha256 "$K/"
