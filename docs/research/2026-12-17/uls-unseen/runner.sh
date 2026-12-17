set -eu
lang=$1
action=$2
lead=$3
export PATH=/trial/tools:/trial/tools/openjdk/bin:/usr/local/cargo/bin:/usr/bin:/bin
export RUSTUP_TOOLCHAIN=1.98.1 CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0 CARGO_PROFILE_TEST_DEBUG=0
export CARGO_HOME=/trial/home/cargo PYTHONDONTWRITEBYTECODE=1
case "$lang" in
js) exec node --test "$lead" ;;
ts)
    if [ "$action" = build ]; then
        exec node /trial/tools/node_modules/typescript/bin/tsc --target es2022 --strict \
            --skipLibCheck --module commonjs --typeRoots /trial/tools/node_modules/@types \
            --types node --rootDir . --outDir dist --noEmitOnError "$lead"
    fi
    exec node --test "dist/$(echo "$lead"|sed 's/\.ts$/.js/')" ;;
py) exec python3 -m pytest -n 2 -q -rP -p no:cacheprovider -k SeekableTest "$lead" ;;
java)
    jars=/trial/tools/jars
    if [ "$action" = build ]; then
        exec javac -J-XX:TieredStopAtLevel=1 -proc:none -cp "$jars/*" -d classes $(find . -name '*.java' -print)
    fi
    exec java -XX:TieredStopAtLevel=1 -cp "classes:$jars/*" org.junit.platform.console.ConsoleLauncher \
        execute --disable-ansi-colors --fail-if-no-tests --scan-classpath --details summary ;;
rs)
    name=$(basename "$lead" .rs)
    exec cargo +1.98.1 nextest run --locked --offline --no-fail-fast --no-capture --test "$name" ;;
esac
