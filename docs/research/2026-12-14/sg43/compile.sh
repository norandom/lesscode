#!/usr/bin/env bash
set -euo pipefail
if command -v python3 || command -v python; then exit 1; fi
ln -s "$JAVA_HOME" jdk
java -version
./z3 --version
bash compile.sh
for arm in base clean changed; do
    sha256sum "$arm/java/org/apache/commons/csv/CSVParser.java"
done
