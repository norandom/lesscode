set -eu
cd "$W"
grep -q "cannot be used with '--no-run'" records/rs/plain/build.err
test ! -e records/rs/plain/exit
mv records/rs/plain records/rs/setup
mv work/rs/plain work/rs/setup
mv records/rs/selected records/rs/setup/selected
cp kit/compiled.py kit/initial.py
sed -i "s/cmd.replace('--lib --test smoke'/cmd.replace('--no-fail-fast --lib --test smoke'/" kit/compiled.py
