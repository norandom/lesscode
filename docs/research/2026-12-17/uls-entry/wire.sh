set -eu
cp "$K/entry.rs" "$W/source/native/src/entry.rs"
sed -i '/^pub fn run(cmd: DeconvoluteCommand)/i #[path = "entry.rs"]\nmod entry;\n
/^pub fn run(cmd: DeconvoluteCommand)/a\    if entry::check(\&cmd)? {\n        return Ok(1);\n    }' "$W/source/native/src/cli_deconvolute.rs"
