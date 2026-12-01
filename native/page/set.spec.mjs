// The set page, opened from disk in a headless browser (.kiro/specs/report-set, task 2.1). For each
// fixed set beside this file a page is written from run.html and the library, with the set inside,
// as the tool will write it. Nothing here is part of the tool or of its build.
//
// Run with verification/playwright.config.mjs; see there.
import { test, expect } from '../../verification/node_modules/@playwright/test/index.mjs';
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));

function put(text, marker, value) {
  const at = text.indexOf(marker);
  if (at < 0) throw new Error(`the page has no ${marker}`);
  return text.slice(0, at) + value + text.slice(at + marker.length);
}
const template = put(readFileSync(join(here, 'run.html'), 'utf8'), '/*LIB*/', readFileSync(join(here, 'htm-preact-standalone.umd.js'), 'utf8'));
const fixed = (name) => JSON.parse(readFileSync(join(here, `${name}.json`), 'utf8'));
function written(out, name, set) {
  mkdirSync(join(out, 'pages'), { recursive: true });
  const path = join(out, 'pages', `${name}.html`);
  writeFileSync(path, put(template, '/*SET*/null', JSON.stringify(set).replaceAll('<', '\\u003c')));
  return pathToFileURL(path).href;
}

// Opens a page and keeps what went wrong in it: script failures and requests that left the disk.
async function open(page, testInfo, name, set, width = 1280) {
  const seen = { failures: [], requests: [] };
  page.on('pageerror', (error) => seen.failures.push(String(error)));
  page.on('request', (request) => { if (!request.url().startsWith('file:')) seen.requests.push(request.url()); });
  await page.setViewportSize({ width, height: 800 });
  await page.goto(written(testInfo.config.metadata.out, name, set));
  await expect(page.locator('html')).toHaveAttribute('data-drawn', 'true');
  await expect(page.locator('html')).toHaveAttribute('data-state', 'set');
  return seen;
}
const clean = (seen) => { expect(seen.failures).toEqual([]); expect(seen.requests).toEqual([]); };
const kpi = (page, label) => page.locator('li.kpi').filter({ has: page.locator('.klabel', { hasText: label }) }).locator('.kvalue');
const shot = (page, testInfo, name) => page.screenshot({ path: join(testInfo.config.metadata.out, 'pictures', `${name}.png`), fullPage: true });

test('six refactorings across projects: the result first, the code, the headline numbers, the results', async ({ page }, testInfo) => {
  const set = fixed('set-six');
  const seen = await open(page, testInfo, 'set-six', set);
  await expect(page.locator('main.set')).toHaveAttribute('data-width', 'projects');
  // 4.11: the title states the result in one sentence.
  const title = await page.locator('main.set h1').innerText();
  for (const part of ['6 refactorings in 3 projects', 'simplicity improved in 4, mixed in 2', 'tests pass before and after in 5 of 6', '1 judged by lesscode, 5 reported by their authors']) expect(title).toContain(part);
  // 11.1, 11.2, 11.4: the head and one row of code per refactoring, under it.
  const head = await page.locator('dl.meta.head dt').allInnerTexts();
  expect(head).toEqual(['Projects', 'Author', 'Tool', 'Date']);
  await expect(page.locator('table.revs tbody tr')).toHaveCount(6);
  // 3.7: an anonymized project withholds its branch.
  const anonymized = set.steps.filter((s) => s.code.withheld).map((s) => s.id);
  expect(anonymized.length).toBeGreaterThan(0);
  for (const id of anonymized) await expect(page.locator('table.revs tbody tr').nth(Number(id) - 1).locator('td').nth(1)).toHaveText('withheld');
  // 4.12: the six headline numbers of R202, and the limit of the evidence in words.
  await expect(kpi(page, 'Refactorings')).toHaveText('6');
  await expect(kpi(page, 'Simplicity improved')).toHaveText('4 of 6');
  await expect(kpi(page, 'Tests pass before and after')).toHaveText('5 of 6');
  await expect(kpi(page, 'Accepted by lesscode')).toHaveText('1 of 6');
  await expect(kpi(page, 'Values measured by lesscode')).toHaveText('18 of 36');
  await expect(kpi(page, 'Functions with no killed mutant')).toHaveText('9 of 27');
  await expect(page.locator('p.limit')).toContainText('18 of 36 values are reported');
  await expect(page.locator('p.limit')).toContainText('only that nothing got worse');
  // 4.13, 4.14: one row per refactoring with a mark per group; "mixed" has the neutral mark.
  await expect(page.locator('table.results tbody tr')).toHaveCount(6);
  const mixed = page.locator('table.results .rm', { hasText: 'mixed' });
  await expect(mixed).toHaveCount(2);
  for (const i of await mixed.locator('i').all()) await expect(i).toHaveClass('neutral');
  // 4.15: one block per refactoring, its parts in one order; eight drawings to one scale.
  await expect(page.locator('.setstep')).toHaveCount(6);
  await expect(page.locator('.bowl svg')).toHaveCount(8);
  const orders = await page.locator('.setstep').evaluateAll((all) => all.map((s) => [...s.querySelectorAll('h3 > [data-term]:first-child')].map((t) => t.dataset.term)));
  const want = ['simplicity', 'safety', 'cost', 'call-graph', 'state-space'];
  for (const order of orders) expect(order).toEqual(want.filter((w) => order.includes(w)));
  // 4.16: a dimension that was not measured is one line.
  for (const [i, st] of set.steps.entries()) {
    const none = [...new Set(st.metrics.filter((r) => r.result === 'not measured').map((r) => r.dimension))].filter((d) => !st.metrics.some((r) => r.dimension === d && r.result !== 'not measured'));
    const line = page.locator('.setstep').nth(i).locator('p[data-missing]');
    if (none.length) expect((await line.getAttribute('data-missing')).split(' ').sort()).toEqual(none.sort()); else await expect(line).toHaveCount(0);
  }
  clean(seen);
  await shot(page, testInfo, 'set-six-1280');
});

test('every label is a term of the set, and the glossary holds exactly the set\'s terms', async ({ page }, testInfo) => {
  const set = fixed('set-six');
  const seen = await open(page, testInfo, 'set-six-terms', set);
  const terms = set.vocabulary.terms;
  // 10.1, 10.7: an element marked with a term prints that term's label.
  const marked = await page.locator('main.set [data-term]').evaluateAll((all) => all.map((e) => [e.dataset.term, e.textContent.trim()]));
  expect(marked.length).toBeGreaterThan(100);
  for (const [id, said] of marked) {
    expect(Object.keys(terms), `the page names the term ${id}`).toContain(id);
    expect([terms[id].label, terms[id].label.toLowerCase()]).toContain(said);
  }
  const values = await page.locator('main.set [data-value-of]').evaluateAll((all) => all.map((e) => [e.dataset.valueOf, e.textContent.trim()]));
  for (const [of, said] of values) expect(terms[of].values, `${said} is a value of ${of}`).toContain(said);
  // No head of a section, column or field still says one of the earlier words.
  const heads = (await page.locator('main.set :is(h1, h2, h3, h4, th, dt, .klabel)').allInnerTexts()).join('\n').toLowerCase();
  for (const old of ['lens', 'planted fault', 'handed in', 'noticed', 'protection', 'local complexity', 'behaviour kept', 'stated']) expect(heads).not.toContain(old);
  // 10.6: the glossary lists the carried terms, and only those.
  const glossary = await page.locator('[data-glossary]').evaluateAll((all) => all.map((e) => e.dataset.glossary));
  expect([...glossary].sort()).toEqual(Object.keys(terms).sort());
  // 10.4: the custom metrics stand with their definitions.
  const custom = set.steps.flatMap((s) => s.metrics).filter((r) => r.custom).map((r) => r.custom.label);
  for (const label of new Set(custom)) await expect(page.locator('.appendix dl.gloss dt', { hasText: label })).toHaveCount(1);
  clean(seen);
});

test('bars before and after: every value of a refactoring once in the body, no custom metric in a sum', async ({ page }, testInfo) => {
  const set = fixed('set-six');
  const seen = await open(page, testInfo, 'set-six-bars', set);
  // 4.18: each row of a refactoring that has values is drawn once in its block.
  const drawn = await page.locator('.setstep .brow[data-row]').evaluateAll((all) => all.map((e) => e.dataset.row));
  expect(new Set(drawn).size).toBe(drawn.length);
  const expected = set.steps.flatMap((s) => s.metrics.map((r, i) => [s.id + ':' + i, r])).filter(([, r]) => r.result !== 'not measured').map(([k]) => k);
  expect([...drawn].sort()).toEqual(expected.sort());
  // 4.17: two bars where both values are numbers; the summed bars name only terms.
  const numeric = set.steps.flatMap((s) => s.metrics.map((r, i) => [s.id + ':' + i, r])).filter(([, r]) => typeof r.before === 'number' && typeof r.after === 'number').map(([k]) => k);
  for (const k of numeric) await expect(page.locator(`.brow[data-row="${k}"] .bl`)).toHaveCount(2);
  const summed = page.locator('.summary figure.bars .brow');
  expect(await summed.count()).toBeGreaterThan(0);
  const named = await summed.locator('.bname [data-term]').evaluateAll((all) => all.map((e) => e.dataset.term));
  expect(named.length).toBe(await summed.count());
  for (const id of named) expect(set.vocabulary.terms[id]).toBeTruthy();
  await expect(page.locator('figure.bars .legend2').first()).toContainText('each metric to its own scale');
  clean(seen);
});

test('one report at three widths: across projects, one project, one refactoring', async ({ page }, testInfo) => {
  let seen = await open(page, testInfo, 'set-project', fixed('set-project'));
  await expect(page.locator('main.set')).toHaveAttribute('data-width', 'project');
  await expect(page.locator('main.set h1')).toContainText('in drift-rdp');
  await expect(page.locator('table.results thead [data-term="project"]')).toHaveCount(0);
  await expect(page.locator('table.revs thead [data-term="project"]')).toHaveCount(0);
  clean(seen);
  await shot(page, testInfo, 'set-project-1280');
  const one = fixed('set-run');
  seen = await open(page, testInfo, 'set-run', one);
  // 12.3: the refactoring's own headline numbers, its code in the head, no table and no sum.
  await expect(page.locator('main.set')).toHaveAttribute('data-width', 'run');
  await expect(page.locator('table.results')).toHaveCount(0);
  await expect(page.locator('table.revs')).toHaveCount(0);
  await expect(page.locator('.summary figure.bars')).toHaveCount(0);
  const head = await page.locator('dl.meta.head dt').allInnerTexts();
  expect(head).toEqual(['Project', 'Repository', 'Branch', 'Commit before', 'Commit after', 'Uncommitted changes', 'Author', 'Tool', 'Date']);
  await expect(page.locator('dl.meta.head dd').nth(4)).toHaveText(one.steps[0].code.after);
  for (const label of ['Verdict', 'Simplicity', 'Test suite result', 'Mutants killed', 'Values measured by lesscode', 'Functions with no killed mutant']) await expect(kpi(page, label)).toHaveCount(1);
  await expect(page.locator('.setstep')).toHaveCount(1);
  clean(seen);
  await shot(page, testInfo, 'set-run-1280');
});

test('work in which a model took part: the endpoint check beside the verdict, results not valid counted apart', async ({ page }, testInfo) => {
  const seen = await open(page, testInfo, 'set-model', fixed('set-model'));
  const step = (i) => page.locator('.setstep').nth(i);
  // 13.4, 13.2, 13.1 and 13.3.
  await expect(step(0).locator('[data-endpoint]')).toHaveCount(0);
  await expect(step(1).locator('[data-endpoint]')).toHaveAttribute('data-endpoint', 'not checked');
  await expect(step(1).locator('[data-endpoint]')).toContainText('endpoint not checked');
  await expect(step(2).locator('[data-endpoint]')).toHaveAttribute('data-endpoint', 'endpoint lowered the process');
  await expect(step(2).locator('[data-endpoint] li')).toHaveCount(2);
  await expect(step(2)).toHaveAttribute('data-valid', 'false');
  await expect(kpi(page, 'Not valid')).toHaveText('1 of 3');
  await expect(kpi(page, 'Accepted by lesscode')).toHaveText(/ of 2$/);
  await expect(page.locator('main.set h1')).toContainText('1 not valid');
  await expect(page.locator('table.results tbody tr[data-valid="false"]')).toHaveCount(1);
  clean(seen);
});

// Task 2.2: a set picked or dropped replaces the one shown; a file that is not one leaves it in place.
test('a set handed to the page replaces the first; what is not a set leaves it and names the part', async ({ page }, testInfo) => {
  const out = testInfo.config.metadata.out, files = join(out, 'files');
  mkdirSync(files, { recursive: true });
  const six = fixed('set-six'), project = fixed('set-project');
  const file = (name, text) => { const path = join(files, name); writeFileSync(path, text); return path; };
  const picked = file('drift-rdp.json', JSON.stringify(project));
  const wrong = {
    'another-kind.json': [JSON.stringify({ ...project, kind: 'lesscode report' }), 'kind'],
    'not-json.txt': ['steps: 6', 'not JSON'],
    'newer.json': [JSON.stringify({ ...project, schema: 2 }), 'schema'],
    'no-steps.json': [JSON.stringify({ ...project, steps: undefined }), 'steps'],
    'no-vocabulary.json': [JSON.stringify({ ...project, vocabulary: undefined }), 'vocabulary'],
    // Task 2.5: a part the format does not know, in the head and in a step, as the command refuses it.
    'unknown-in-head.json': [JSON.stringify({ ...project, overall: 'improved' }), 'overall: the format does not know this part'],
    'unknown-in-step.json': [JSON.stringify({ ...project, steps: project.steps.map((s, i) => (i ? s : { ...s, lens: [] })) }), 'steps[0].lens: the format does not know this part'],
  };
  const seen = await open(page, testInfo, 'set-load', six);
  const from = page.locator('dl.meta.head dd').last();
  const pick = page.locator('.setbar input[type=file]');
  await expect(from).toContainText('report written into this page');
  await pick.setInputFiles(picked);
  await expect(page.locator('main.set')).toHaveAttribute('data-width', 'project');
  await expect(from).toContainText('report loaded from drift-rdp.json');
  for (const [name, [text, part]] of Object.entries(wrong)) {
    await pick.setInputFiles(file(name, text));
    await expect(page.locator('.set .notice')).toContainText(name);
    await expect(page.locator('.set .notice')).toContainText(part);
    await expect(page.locator('main.set')).toHaveAttribute('data-width', 'project');
    await expect(from).toContainText('report loaded from drift-rdp.json');
  }
  // Dropped on the page; a set with an anonymized project looks as it does when written in (5.5).
  await page.evaluate((text) => {
    const carried = new DataTransfer();
    carried.items.add(new File([text], 'dropped.json', { type: 'application/json' }));
    document.dispatchEvent(new DragEvent('drop', { dataTransfer: carried, bubbles: true, cancelable: true }));
  }, JSON.stringify(six));
  await expect(from).toContainText('report loaded from dropped.json');
  await expect(page.locator('.set .notice')).toHaveCount(0);
  const body = () => page.locator('main.set').evaluate((m) => [...m.children].filter((c) => !c.matches('dl.meta.head, .setbar, .appendix:last-child')).map((c) => c.innerText).join('\n'));
  const loaded = await body();
  // Nothing is kept between openings (5.6).
  await page.reload();
  await expect(from).toContainText('report written into this page');
  const again = await body();
  writeFileSync(join(out, 'loaded.txt'), loaded);
  writeFileSync(join(out, 'written-in.txt'), again);
  expect(again).toBe(loaded);
  clean(seen);
});

// Task 2.5: a set written into the page is checked as a loaded one; with an unknown part it is not shown.
test('a set written into the page with a part the format does not know is not shown, and the part is named', async ({ page }, testInfo) => {
  const project = fixed('set-project');
  const cases = {
    'set-unknown-in-head': [{ ...project, overall: 'improved' }, 'overall: the format does not know this part'],
    'set-unknown-in-step': [{ ...project, steps: project.steps.map((s, i) => (i ? s : { ...s, lens: [] })) }, 'steps[0].lens: the format does not know this part'],
  };
  for (const [name, [set, part]] of Object.entries(cases)) {
    const failures = [];
    const listen = (error) => failures.push(String(error));
    page.on('pageerror', listen);
    await page.goto(written(testInfo.config.metadata.out, name, set));
    await expect(page.locator('html')).toHaveAttribute('data-state', 'cannot-read');
    await expect(page.locator('body')).toContainText('The set written into this page cannot be read.');
    await expect(page.locator('body')).toContainText(part);
    await expect(page.locator('main.set')).toHaveCount(0);
    page.off('pageerror', listen);
    expect(failures).toEqual([]);
  }
});

// Task 2.3: the layout for paper. The set page has no folded part of its own; a folded part is added
// beside it, so that the three ways into the state for paper can be seen to open it.
const FOLDED = () => document.addEventListener('DOMContentLoaded', () => {
  const d = document.createElement('details'); d.id = 'probe'; d.innerHTML = '<summary>folded</summary><p>inside</p>'; document.body.prepend(d);
  window.printed = 0; window.print = () => { window.printed += 1; };
});

test('for paper: the control, the browser\'s own print and the address each open what is folded', async ({ page }, testInfo) => {
  await page.addInitScript(FOLDED);
  const set = fixed('set-six'), seen = await open(page, testInfo, 'set-print', set);
  const probe = page.locator('#probe');
  await expect(probe).not.toHaveAttribute('open', '');
  await page.evaluate(() => window.dispatchEvent(new Event('beforeprint')));
  await expect(probe).toHaveAttribute('open', '');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-drawn', 'true');
  await expect(probe).not.toHaveAttribute('open', '');
  await page.getByRole('button', { name: 'Save as PDF' }).click();
  await expect(probe).toHaveAttribute('open', '');
  expect(await page.evaluate(() => window.printed)).toBe(1);
  await page.goto(page.url() + '#print');
  await page.reload();
  await expect(page.locator('html')).toHaveAttribute('data-drawn', 'true');
  await expect(probe).toHaveAttribute('open', '');
  clean(seen);
});

test('for paper: no control, the light scheme under a dark screen, and the result on the first sheet', async ({ page }, testInfo) => {
  // A sheet of A4 with the page's margins of 14 mm, in CSS pixels of 1/96 inch.
  const SHEET = { width: Math.floor((210 - 28) / 25.4 * 96), height: Math.floor((297 - 28) / 25.4 * 96) };
  for (const name of ['set-six', 'set-run']) {
    const seen = await open(page, testInfo, `${name}-paper`, fixed(name), SHEET.width);
    await page.emulateMedia({ media: 'print', colorScheme: 'dark' });
    await expect(page.locator('.setbar')).toBeHidden();
    expect(await page.evaluate(() => getComputedStyle(document.body).backgroundColor)).toBe('rgb(255, 255, 255)');
    // 6.6 as amended: title, head, code and summary end before the first sheet does.
    const bottom = (selector) => page.locator(selector).first().evaluate((e) => e.getBoundingClientRect().bottom + window.scrollY);
    const parts = { title: await bottom('main.set h1'), head: await bottom('dl.meta.head'), summary: await bottom('p.limit') };
    if (name === 'set-six') parts.code = await bottom('table.revs');
    testInfo.annotations.push({ type: `${name} first sheet`, description: JSON.stringify({ sheet: SHEET, parts }) });
    for (const [part, at] of Object.entries(parts)) expect(at, `${name}: ${part} ends at ${Math.round(at)} px`).toBeLessThanOrEqual(SHEET.height);
    await shot(page, testInfo, `${name}-print-dark`);
    await page.emulateMedia({ media: 'screen', colorScheme: 'light' });
    clean(seen);
  }
});

// Task 2.4: both colour schemes, the width of a phone, and the keyboard (4.9).
test('light and dark, 1,280 and 400 wide, without the page scrolling sideways', async ({ page }, testInfo) => {
  for (const name of ['set-six', 'set-run']) {
    for (const scheme of ['light', 'dark']) {
      for (const width of [1280, 400]) {
        await page.emulateMedia({ colorScheme: scheme });
        const seen = await open(page, testInfo, `${name}-${scheme}-${width}`, fixed(name), width);
        await page.waitForTimeout(300);
        const wide = await page.evaluate(() => ({ scroll: document.documentElement.scrollWidth, client: document.documentElement.clientWidth, ink: getComputedStyle(document.body).color, bg: getComputedStyle(document.body).backgroundColor }));
        expect(wide.scroll, `${name}, ${scheme}, ${width}: the page is ${wide.scroll} px wide in a window of ${wide.client}`).toBeLessThanOrEqual(wide.client + 1);
        expect(wide.bg).toBe(scheme === 'dark' ? 'rgb(30, 31, 34)' : 'rgb(247, 248, 250)');
        await page.screenshot({ path: join(testInfo.config.metadata.out, 'pictures', `${name}-${scheme}-${width}.png`) });
        clean(seen);
      }
    }
  }
});

test('every control is reached and used by keyboard alone', async ({ page }, testInfo) => {
  await page.addInitScript(FOLDED);
  const seen = await open(page, testInfo, 'set-keyboard', fixed('set-six'));
  const focused = () => page.evaluate(() => { const e = document.activeElement; return e ? e.tagName + (e.type ? ':' + e.type : '') + (e.textContent ? ':' + e.textContent.trim().slice(0, 20) : '') : ''; });
  // Tab until the file control has the focus, open it by keyboard, and give it a set.
  let steps = 0;
  while (!(await focused()).startsWith('INPUT:file') && steps < 40) { await page.keyboard.press('Tab'); steps += 1; }
  expect(await focused()).toMatch(/^INPUT:file/);
  const [chooser] = await Promise.all([page.waitForEvent('filechooser'), page.keyboard.press('Space')]);
  const file = join(testInfo.config.metadata.out, 'files', 'by-keyboard.json');
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, JSON.stringify(fixed('set-run')));
  await chooser.setFiles(file);
  await expect(page.locator('main.set')).toHaveAttribute('data-width', 'run');
  // The control that saves as PDF, by keyboard.
  steps = 0;
  while (!(await focused()).startsWith('BUTTON') && steps < 40) { await page.keyboard.press('Tab'); steps += 1; }
  expect(await focused()).toContain('Save as PDF');
  await page.keyboard.press('Enter');
  expect(await page.evaluate(() => window.printed)).toBe(1);
  clean(seen);
});

test('the text of a set is shown as text, never as markup or a program', async ({ page }, testInfo) => {
  const set = fixed('set-six');
  const evil = '<script>window.ran = true</script><b>bold</b>';
  set.notes = [{ text: evil, by: '<i>someone</i>' }];
  set.steps[0].title = '<img src=x onerror="window.ran = true">';
  const seen = await open(page, testInfo, 'set-markup', set);
  expect(await page.evaluate(() => window.ran === true)).toBe(false);
  await expect(page.locator('main.set').getByText(evil)).toHaveCount(1);
  await expect(page.locator('main.set b', { hasText: 'bold' })).toHaveCount(0);
  await expect(page.locator('main.set img')).toHaveCount(0);
  clean(seen);
});
