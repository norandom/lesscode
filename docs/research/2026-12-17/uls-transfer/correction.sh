set -eu
cd "$W"
# TS2722 follows the constant unconditional throw. Keep strict narrowing
# and make the always-true test opaque to the compiler for this arm only.
grep -q TS2722 records/ts/other/build.out
test ! -e records/ts/other/suite.out
mv records/ts/other records/ts/unbuilt
mv copies/ts/other copies/ts/unbuilt
sed -e 's/logs.mkdir()/logs.mkdir(exist_ok=True)/' \
    -e "s/^for lang in .*/for lang in ['ts']:/" \
    -e "s/^    for key in .*/    for key in ['other']:/" \
    -e 's/if (true) throw new Error/if (Boolean(1)) throw new Error/' kit/compare.py > kit/corrected.py
