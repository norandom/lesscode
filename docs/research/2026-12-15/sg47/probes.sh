# Shared by both specimens. Run in the frozen repository with all output outside.
probe() {
    local label=$1 expected=$2 solver=$3 previous=${4:--} profile=${5:-$contract} status=0
    timeout 30 schedule "$profile" "$solver" "$previous" > "$out/$label.json" 2> "$out/$label.log" || status=$?
    printf '%s %s %s\n' "$(date -Is)" "$label" "$status"
    test "$status" = "$expected"
}
baseline() {
    probe scheduled 0 "$z3"
    probe absent 2 /trial/no-solver "$prior"
    probe mismatch 2 /bin/true "$prior"
    for label in absent mismatch; do
        cmp "$prior" "$out/$label.json"
        grep -q 'blocked before edit' "$out/$label.log"
    done
    grep -q 'solver hash mismatch' "$out/mismatch.log"
    test -z "$(git status --porcelain)"
}
drift() {
    local name=$1 expected=$2
    git switch -qc "$name"
    git add -u
    git commit -qm "$name"
    probe "stale-$name" 4 "$z3" "$prior"
    probe "$name" "$expected" "$z3"
    cmp "$out/stale-$name.json" "$out/$name.json"
    if test "$expected" = 3; then
        grep -q 'ordinary checks available' "$out/$name.log"
    fi
}
