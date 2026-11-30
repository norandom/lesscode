// report-set task 7.4: what the page of the set of six shows for paper, so that the text of each PDF
// can be held against it. The page is written as the tool writes it (as native/page/set.spec.mjs
// does), opened with the print mark, and read: every drawing's caption and the names along its
// rim, the text of the controls, and every folded part.
//
//   node docs/experiments/report-set/pdf/page-record.mjs <out directory> [<fixed set, default set-six>]
import { chromium } from '../../../../verification/node_modules/@playwright/test/index.mjs';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { pathToFileURL } from 'node:url';

const [, , out, name = 'set-six'] = process.argv;
const page_dir = new URL('../../../../native/page/', import.meta.url);
const read = (name) => readFileSync(new URL(name, page_dir), 'utf8');
const put = (text, marker, value) => {
  const at = text.indexOf(marker);
  if (at < 0) throw new Error(`the page has no ${marker}`);
  return text.slice(0, at) + value + text.slice(at + marker.length);
};
const set = JSON.parse(read(`${name}.json`));
const html = put(put(read('run.html'), '/*LIB*/', read('htm-preact-standalone.umd.js')), '/*SET*/null', JSON.stringify(set).replaceAll('<', '\\u003c'));
const file = join(out, `${name}.html`);
writeFileSync(file, html);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1280, height: 800 } });
const failures = [];
page.on('pageerror', (e) => failures.push(String(e)));
await page.goto(pathToFileURL(file).href + '#print');
await page.waitForSelector('html[data-drawn="true"]', { timeout: 10000 });
await page.emulateMedia({ media: 'print' });
const record = await page.evaluate(() => ({
  drawings: [...document.querySelectorAll('figure.bowl')].map((f) => ({
    said: f.querySelector('figcaption').textContent.trim(),
    labels: [...f.querySelectorAll('svg text')].map((t) => t.textContent.trim()),
  })),
  controls: [...document.querySelectorAll('.noprint button, .noprint label')].map((e) => e.firstChild.textContent.trim()),
  folded: [...document.querySelectorAll('details')].map((d) => ({
    open: d.open,
    summary: d.querySelector('summary').textContent.trim(),
    table_heads: [...d.querySelectorAll('table th')].map((t) => t.textContent.trim()),
  })),
  per_function: [...document.querySelectorAll('h3')].filter((h) => h.textContent.startsWith('Planted faults per function')).map((h) => ({
    in_folded: !!h.closest('details'),
    functions: [...h.nextElementSibling.querySelectorAll('tbody tr td:first-child')].map((t) => t.textContent.trim()),
  })),
  title: document.querySelector('main.set h1').textContent.trim(),
}));
record.failures = failures;
writeFileSync(join(out, name === 'set-six' ? 'page-record.json' : `page-record-${name}.json`), JSON.stringify(record, null, 1));
console.log(`${record.drawings.length} drawings, ${record.folded.length} folded parts, ${record.per_function.length} tables of functions`);
await browser.close();
