set -eu
cd /work/core
p=/research/rd113
cp "$p/imports.rs" examples/rd113.rs
cp "$p/adverse.rs" examples/adverse.rs
sh "$p/variant.sh" > /work/controls
cmp /work/controls "$p/guarded.jsonl"
sed '/^fn main()/,$d' examples/guarded.rs > examples/links.inc
cp /research/rd114/seed.rs examples/seed.rs
cargo build --locked --offline --example seed -j 6
