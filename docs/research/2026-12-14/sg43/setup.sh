#!/usr/bin/env bash
# TRIAL is the SG42 scratch directory containing the locked invoker and Z3.
set -euo pipefail
day=docs/research/2026-12-14
j=docs/research/2026-12-13/sg8
a=${TRIAL:?}/java
mkdir "$a"
cp "$TRIAL/verifier/target/debug/invoke" "$TRIAL/solver/usr/bin/z3" "$a/"
cp docs/experiments/state-consolidation/iterator-discovery/GuardReplay.java "$j/compile.sh" "$a/"
sed -n '/^fn expression(/,/^}/p' "$j/trial.rs" > "$a/expression.rs"
cp "$day/sg43/protocol.md" "$a/"
cd "$a"
rev=2bd66bf181d44ffc92806f585d3955e915666f7f
curl -fsSL --retry 2 "https://codeload.github.com/apache/commons-csv/tar.gz/$rev" -o csv.tar.gz
curl -fsSL --retry 2 https://repo.maven.apache.org/maven2/commons-io/commons-io/2.22.0/commons-io-2.22.0.jar -o io.jar
tar xf csv.tar.gz --strip-components=1 "commons-csv-$rev/src/main/java" "commons-csv-$rev/pom.xml" "commons-csv-$rev/LICENSE.txt" "commons-csv-$rev/NOTICE.txt"
sha256sum -c <<'PINS'
591b61ec8e5b37c876beafb4f78812cbd39ac47aa5ce3d300616d4e39b5467ce  invoke
5def71f04f8df16e633c084f611a7cd9fbe633cd87d5016e980ee18949e769b5  z3
2b9a7b1f726fb86216dbd2c8321eabe0221dbd5b1be81c18e1cb53811b104758  io.jar
58f4300eefe280ff9e99e2bc36252225177233deb96be7d35a788bb76828430b  GuardReplay.java
bfe10911dac9f3c54ae1b21a4848ede25944f87a09763f3c4fc50d7fbabf1e63  src/main/java/org/apache/commons/csv/CSVParser.java
PINS
git init -q
git add src/main/java
test "$(git write-tree --prefix=src/main/java/)" = 8ca3a6cfdd9d1ed86508f5e8e61ffbb234ccad49
