set -euo pipefail
cd "$V"
python3 -B "$J/audit.py"
tar cJf "$J/results.tar.xz" start352 evaluated352 build-352.log solver.log migration/{progress.json,hashes,started,ended} new-*/{oracle.json,initial.log,execution.log,*-results,raw/*/*.*}
mkdir verify352
(cd verify352;tar xf "$J/results.tar.xz";python3 -B "$J/audit.py";du -sb .)
du -sk .
(cd "$J";sha256sum *.py *.sh protocol.md results.tar.xz > SHA256SUMS;sha256sum --quiet -c SHA256SUMS;wc -l *.py *.sh |tail -1;stat -c '%s' results.tar.xz)
