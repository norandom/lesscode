set -eu
lang=$1
arm=$2
kind=$3
mode=$4
cd /results
mkdir work
cp -R "/inputs/$kind/$lang/$arm/." work/
cd work
export LC_ALL=C.UTF-8
case $lang in
    py)
        PYTHONPATH=src python3 -B src/observe.py "$mode" "$kind"
        ;;
    js)
        # Run the ESM sources in an explicit module scope, outside the package build.
        printf '{"type":"module"}\n' > src/package.json
        /tools/node observe.mjs js "$mode"
        ;;
    ts)
        /tools/node /tools/node_modules/typescript/bin/tsc --target ES2022 \
            --module NodeNext --moduleResolution NodeNext --strict --skipLibCheck \
            --noEmitOnError --typeRoots /tools/node_modules/@types --types node \
            --outDir emitted/src --traceResolution src/*.ts > ../resolution
        cp observe.mjs emitted/
        sha256sum emitted/src/*.js > ../emit.sha256
        /tools/node emitted/observe.mjs ts "$mode"
        ;;
    java)
        javac -proc:none -cp '/deps/*' -d classes src/main/java/org/apache/commons/csv/*.java Observe.java
        javap -p -c -classpath classes org.apache.commons.csv.Lexer > ../bytecode
        java -cp 'classes:/deps/*' org.apache.commons.csv.Observe "$mode"
        ;;
    rs)
        rustc +1.98.1 --edition 2021 --emit=mir,link -A dead_code src/observe.rs
        cp observe.mir ../mir
        ./observe "$mode"
        ;;
esac
