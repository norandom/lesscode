set -eu
export LC_ALL=C
mkdir work
cd work
(cd /trial && sha256sum -c /probe/inputs.sha256)
dpkg-deb -x /trial/z3.deb .
tar xzf /trial/zlib.tgz --strip-components=1
usr/bin/z3 --version
gcc -dumpfullversion
rustc -V
flags="-std=c11 -O2 -I."
expected='#define ZSWAP32(q) ((((q) >> 24) & 0xff) + (((q) >> 8) & 0xff00) + (((q) & 0xff00) << 8) + (((q) & 0xff) << 24))'
check_macro() {
    gcc $flags -DWIDTH=64 -dM -E "$1" > definitions || exit 1
    grep '^#define ZSWAP32(' definitions > active || exit 1
    test "$(cat active)" = "$expected"
}
check_macro inflate.c
check_macro /probe/probe.c
cat active
mkdir mutant
sed '251s/0xff)/0xfe)/' zutil.h > mutant/zutil.h
cp inflate.c mutant/
if check_macro mutant/inflate.c; then exit 1; fi
grep -F '0xfe)' active
echo 'changed mask rejected'
if gcc $flags -DWIDTH=32 -c /probe/probe.c 2> width.log; then exit 1; fi
grep -q 'static assertion failed: "unsupported integer widths"' width.log
echo 'wrong width rejected'
gcc $flags -DWIDTH=64 -c /probe/probe.c inflate.c inftrees.c inffast.c zutil.c adler32.c crc32.c
for arm in original clean adverse; do
    echo "inflate arm $arm"
    if test "$arm" != original; then
        # Exploratory replay through both callers using the same tested functions.
        {
            echo "#include <stdint.h>"
            echo "extern uint64_t $arm(unsigned long);"
            sed "s/ZSWAP32(hold)/$arm(hold)/g" inflate.c
        } > variant.c
        test "$(grep -Fc "$arm(hold)" variant.c)" = 2
        gcc $flags -c variant.c -o inflate.o
    fi
    ar rcs libtrial.a probe.o inflate.o inftrees.o inffast.o zutil.o adler32.o crc32.o
    rustc --edition 2021 /probe/main.rs -L . -l static=trial -o run
    ./run "$arm"
done
