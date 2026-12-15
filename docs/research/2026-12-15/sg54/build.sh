#!/usr/bin/env bash
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
b=$d/verifier/src/bin
sed '/^hash=/,$d' "$s/sg53/build.sh" | bash
cp "$s/sg54/observers.rs" "$b/"
sed -i -e '1a include!("observers.rs");' \
   -e '/let status = Command::new("python3")/i\    let id = active_id()?;\n    build_pair(\&id)?;\n    let probes = Command::new("python3").args(["-Bu", "/trial/substitute.py", \&id]).status()?;\n    ensure(probes.success(), "build controls")?;' \
   -e '/let expected = declaration()?/i\    if args.get(1).map(String::as_str) == Some("observe") { return run_observer(args.get(2).ok_or("arm")?); }\n    if args.get(1).map(String::as_str) == Some("sources") { sources(\&load(ACTIVE)?)?; return Ok(()); }' "$b/bind.rs"
sed -i '/let bytes = validated_input/i\    checked_pair(\&id)?;' "$b/live.rs"
sed -i -e '/remove("calls");/a\    original.as_object_mut().ok_or("state")?.remove("build");' \
   -e '/for file in \["observed.json"/i\        bind_receipt(\&id)?;' \
   -e 's/"values.json", "relation.json"/"values.json", "relation.json", "build.json"/' "$b/completion.rs"
sed -i -e '/^out.mkdir()/d' -e '/^files = /d' -e '/^executables = /d' \
   -e 's|\[executables\[side\]\]|[root/"bind","observe",side]|' \
   -e '/^def build(/,/^    return (crate\/module)/d' \
   -e '/^    source={s:build/c\    build=json.loads((out/"build.json").read_bytes())\n    for key in ("sources","base_binary","step_binary"):\n        receipt[key]=build[key]\n    source={s:(out/s/module).read_bytes() for s in ("base","step")}' "$w/criterion.py"
old=$(sha256sum "$w/adapter.sha256" | cut -d' ' -f1)
sed -n '/^hash=/,$p' "$s/sg53/build.sh" | old="$old" w="$w" b="$b" d="$d" bash -e
