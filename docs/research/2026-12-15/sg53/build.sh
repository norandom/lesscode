#!/usr/bin/env bash
# Assemble the prior source, then add a single validation boundary before capture.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
b=$d/verifier/src/bin
sed '/^sed -n /,$d' "$s/sg52/build.sh" | bash
cp "$s/sg53/relation.rs" "$b/"
sed -i -e '1a include!("relation.rs");' \
    -e '/fs::File::create_new(\&query)/c\    let bytes = validated_input(\&id, \&input, call)?;\n    fs::File::create_new(\&query)?.write_all(\&bytes)?;' "$b/live.rs"
sed -i 's/"observed.json", "inputs.json"/"observed.json", "inputs.json", "predicted.json", "values.json", "relation.json"/' "$b/completion.rs"
# Run mutations outside the 13-second invocation timeout, before the first call.
old=$(sha256sum "$w/adapter.sha256" | cut -d' ' -f1)
sed -i '/reply=sp.check_output/i\        if "solver" not in receipt:\n            sp.run(["python3","-B","/trial/inject.py",str(out)],check=True,timeout=300)' "$w/criterion.py"
hash=$(sha256sum "$w/criterion.py" | cut -d' ' -f1)
sed -i "s/^.*  criterion.py$/$hash  criterion.py/" "$w/adapter.sha256"
hash=$(sha256sum "$w/adapter.sha256" | cut -d' ' -f1)
sed -i "s/$old/$hash/" "$b/bind.rs"
sed -n '/^bash /,$p' "$s/sg51/build.sh" | d="$d" w="$w" bash -e
