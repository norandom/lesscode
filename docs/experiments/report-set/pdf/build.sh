#!/bin/sh
# report-set task 7.4: lesscode-core and the binary of the PDF tests, built on Linux into /target.
set -eu
cargo build --locked --bin lesscode-core > /out/linux-build.log 2>&1
cargo test --locked --no-run --test report_set_pdf >> /out/linux-build.log 2>&1
grep -o '/target/debug/deps/report_set_pdf-[0-9a-f]*' /out/linux-build.log | tail -1 > /target/report_set_pdf.path
cat /target/report_set_pdf.path
