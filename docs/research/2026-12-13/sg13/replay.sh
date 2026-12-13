# From the repository root with TRIAL set to a new absolute scratch directory.
set -eu
Q=docs/research/2026-12-13/sg13
sha256sum -c "$Q/build.sha256"
sha256sum -c "$Q/inputs.sha256"
sha256sum -c "$Q/checks.sha256"
. "$Q/build.sh"
sed -n '/^container() {/,/^}/p' "$P/sg12/prepare.sh" >"$D/container.sh"
curl -fsSL https://deb.debian.org/debian/pool/main/s/strace/strace_6.1-0.1_amd64.deb -o "$D/trace.deb"
curl -fsSL https://deb.debian.org/debian/pool/main/libu/libunwind/libunwind8_1.6.2-3_amd64.deb -o "$D/unwind.deb"
(cd "$D" && sha256sum -c "$P/sg13/trace.sha256")
for pkg in trace unwind; do dpkg-deb -x "$D/$pkg.deb" "$D/trace"; done
container none python3 /day/sg13/policy.py >"$D/policy"
container none sh /day/sg13/produce.sh >"$D/produce.log" 2>&1
sh "$Q/verify.sh"
