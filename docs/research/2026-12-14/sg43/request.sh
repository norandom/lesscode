#!/usr/bin/env bash
set -euo pipefail
hash() { sha256sum "$1" | cut -d' ' -f1; }
declare -A expected=(
    [base]=bfe10911dac9f3c54ae1b21a4848ede25944f87a09763f3c4fc50d7fbabf1e63
    [clean]=a78487a5b99f27c77ce5e2ec5148916cbc43b739df3290e466e2a1fdfc404401
    [changed]=ca5ff8b6ec502c8dc22647ae8ed5719f5bbd62f718933ceb9674692ebdc17ac9
)
for arm in base clean changed; do
    test "$(hash "$arm/java/org/apache/commons/csv/CSVParser.java")" = "${expected[$arm]}"
done
for arm in clean changed; do
    identity="\"base\":\"${expected[base]}\",\"revision\":\"${expected[$arm]}\""
    echo "{$identity,\"target\":\"java\",\"histories\":121}" > "$arm.receipt"
    result=accepted
    if [[ $arm == changed ]]; then result=refused; fi
    echo "{$identity,\"result\":\"$result\"}" > "$arm.verdict"
    {
        sha256sum invoke io.jar z3 GuardReplay.java words protocol.md build.log model.rs expression.rs \
            produce.sh validate.sh trace.awk "$arm.receipt" "$arm.verdict" base.smt2 "$arm.smt2" "$arm.diff.smt2"
        find base/java base/classes "$arm/java" "$arm/classes" -type f -print0 | sort -z | xargs -0 sha256sum
    } > "$arm.plan"
    cat > "$arm.request" <<JSON
{"pins":{$identity,"plan":"$(hash "$arm.plan")","declaration":"$(hash protocol.md)"},
 "produce":["bash","produce.sh","$arm"],"validate":["bash","validate.sh","$arm"],
 "files":["plan","words","base.tsv","step.tsv","base.smt2","step.smt2","difference.smt2","base.out","step.out","difference.out","receipt.json","verdict.json"],
 "receipts":["receipt.json"]}
JSON
done
