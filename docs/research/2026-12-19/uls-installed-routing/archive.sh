set -euo pipefail
cd "$Z"
sha256sum --quiet -c "$V/installed-inputs.sha256"
tar cJf "$I/trial-delta.tar.xz" -T <(awk '{print $2}' "$V/installed-inputs.sha256")
cd "$V"
mkdir -p inspection
cp start353 installed-inputs.sha256 inspection/
cd installed
cp ./*.exit-code ./source-revision.txt ./test.log ./fmt.log ./model-fmt.log ./clippy.log ./sg56-budgets.json ../inspection/
for name in sg56-install.log sg56-project.log sg56/refusals.log sg56/package.txt;do
    if test -f "$name";then cp "$name" ../inspection/;fi
done
cd ..
tar cJf "$I/results.tar.xz" inspection
(cd "$I";sha256sum *.rs *.sh *.tar.xz protocol.md > SHA256SUMS;sha256sum --quiet -c SHA256SUMS;wc -l *.rs *.sh |tail -1;stat -c '%s %n' *.tar.xz)
du -sk . installed inspection
date -Iseconds
