#!/usr/bin/env bash
# Assemble the SG51 adapter and add the check at the native return boundary.
set -euo pipefail
s=docs/research/2026-12-15
d=${TRIAL:?}
w=$d/sg46
b=$d/verifier/src/bin
sed '/^bash /,$d' "$s/sg51/build.sh" | bash
cp "$s/sg52/completion.rs" "$b/"
sed -i -e '1a include!("completion.rs");' \
    -e '/let output = Command::new(SOLVER)/i\    let pending = begin_call(\&query, call)?;' \
    -e '/std::io::stdout()/i\    end_call(pending, \&dir, call)?;' \
    -e 's/^fn finish(/fn seal(/' \
    -e '/^    publish(\&state)$/i\    if status == 0 { issue_contract(\&state)?; }' "$b/live.rs"
sed -i -e '/let expected = declaration()?/i\    if args.get(1).map(String::as_str) == Some("complete") { return complete(); }' \
    -e 's/finish(pending, status.code().unwrap_or(1))?;/if let Err(error) = finish(pending, status.code().unwrap_or(1)) { eprintln!("{error}"); std::process::exit(2); }/' "$b/bind.rs"
sed -n '/^bash /,$p' "$s/sg51/build.sh" | d="$d" w="$w" bash -e
