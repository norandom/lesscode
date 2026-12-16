set -eu
lang=$1
mode=$2
export PATH=/trial/tools:/trial/tools/openjdk/bin:/usr/local/cargo/bin:/usr/bin:/bin
export RUSTUP_TOOLCHAIN=1.98.1 CARGO_NET_OFFLINE=true CARGO_INCREMENTAL=0 CARGO_PROFILE_TEST_DEBUG=0
export CARGO_HOME=/trial/home/cargo PYTHONDONTWRITEBYTECODE=1
case "$lang" in
py)
    export PYTHONPATH=src:/trial/tools/py
    if [ "$mode" = oracle ]; then exec python3 -P /trial/cases/py/src/observe.py sample arms; fi
    exec python3 -m pytest -n 2 -q -p no:cacheprovider tests
    ;;
ts)
    if [ "$mode" = build ]; then
        exec node /trial/tools/node_modules/typescript/bin/tsc --target ES2022 \
          --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck --noEmitOnError \
          --typeRoots /trial/tools/node_modules/@types --types node --outDir dist/src src/*.ts src/test/*.ts
    fi
    if [ "$mode" = oracle ]; then
        cp /trial/cases/ts/observe.mjs dist/
        exec node dist/observe.mjs ts sample
    fi
    exec node --test dist/src/test/*.test.js
    ;;
js)
    if [ "$mode" = oracle ]; then
        cp /trial/cases/js/observe.mjs .
        exec node observe.mjs js sample
    fi
    exec node --import ./test/globals.mjs --test test/unit/*.test.js
    ;;
java)
    jars=/trial/tools/jars
    package=java/org/apache/commons/csv
    if [ "$mode" = build ]; then
        exec javac -J-XX:TieredStopAtLevel=1 -proc:none -cp "$jars/*" -d classes \
          src/main/$package/*.java src/test/$package/*.java
    fi
    if [ "$mode" = oracle ]; then
        javac -proc:none -cp "classes:$jars/*" -d classes /trial/cases/java/Observe.java
        exec java -cp "classes:$jars/*" org.apache.commons.csv.Observe sample
    fi
    exec java -XX:TieredStopAtLevel=1 -cp "classes:$jars/*" org.junit.platform.console.ConsoleLauncher \
        execute --disable-ansi-colors --fail-if-no-tests --scan-classpath --details summary
    ;;
rs)
    if [ "$mode" = oracle ]; then
        cp /trial/cases/rs/src/observe.rs src/
        rustc +1.98.1 --edition 2021 -A dead_code src/observe.rs
        exec ./observe sample
    fi
    exec cargo +1.98.1 nextest run --locked --offline --no-fail-fast
    ;;
esac
