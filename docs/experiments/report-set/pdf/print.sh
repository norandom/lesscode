#!/bin/bash
# report-set task 7.4, the Linux leg, without a network: the PDF of the set of six by command, the
# browser found by the tool itself; the tests with a real browser; then the text of every PDF in
# /out (the one printed on Windows too) through poppler.
set -u
core=/target/debug/lesscode-core
chromium --version > /out/linux-chromium.txt 2>&1

began=$(date +%s.%N)
"$core" step set-pdf /src/native/page/set-six.json --out /out/set-six-linux.pdf \
  > /out/linux-set-pdf.out 2> /out/linux-set-pdf.err
code=$?
ended=$(date +%s.%N)
sleep 1
left=$(pgrep -c chromium || true)
printf '{"exit":%s,"seconds":%s,"chromium_processes_after":%s}\n' \
  "$code" "$(awk "BEGIN{print $ended - $began}")" "$left" > /out/linux-set-pdf.json

"$(cat /target/report_set_pdf.path)" a_real_browser --nocapture --test-threads=1 \
  > /out/linux-real-tests.log 2>&1
echo $? > /out/linux-real-tests.exit

for pdf in /out/set-six-linux.pdf /out/set-six-windows.pdf; do
  [ -f "$pdf" ] || continue
  name=$(basename "$pdf" .pdf)
  pdftotext -layout "$pdf" "/out/$name.txt"
  pdftotext "$pdf" "/out/$name.plain.txt"
  pdfinfo "$pdf" > "/out/$name.info" 2>&1
  pdffonts "$pdf" >> "/out/$name.info" 2>&1
done
cat /out/linux-set-pdf.json
