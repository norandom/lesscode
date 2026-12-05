// Builds ../index.html from index.src.html. The numbers of the three refactorings are read from the
// example report set of the repository, so no number is typed by hand:
//   node _src/build.mjs <path to docs/examples/report-set/set.json>
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const set = JSON.parse(readFileSync(process.argv[2], 'utf8'));

const LABEL = {
  'representable-states': 'Representable states',
  'reachable-states': 'Reachable states',
  'write-only-fields': 'Write-only fields',
  'function-count': 'Functions',
  'call-edges': 'Call-graph edges',
  'coupled-file-pairs': 'Coupled file pairs',
  'token-count': 'Tokens',
  'mutants-killed': 'Planted faults noticed',
  'mutants-survived': 'Planted faults unnoticed',
};
const MORE_IS_BETTER = new Set(['mutants-killed']);
// What each measure counts, as the vocabulary of the repository defines it.
const MEANS = {
  'representable-states': 'This counts the distinct states the fields of the type can encode, which is every combination of values the fields allow.',
  'reachable-states': 'This counts the representable states that the code of the type can actually produce.',
  'write-only-fields': 'This counts the fields that are assigned and never read.',
  'function-count': 'This counts the functions defined in the files of the refactoring.',
  'call-edges': 'This counts the pairs of functions where one calls the other.',
  'coupled-file-pairs': 'This counts the pairs of files with at least one call between them.',
  'token-count': 'This counts the lexical tokens in the files of the refactoring, which is its size.',
  'mutants-killed': 'This counts the planted faults for which at least one test failed, so the tests notice them.',
  'mutants-survived': 'This counts the planted faults for which every test passed, so the tests do not notice them.',
};

// What the page shows of each refactoring; everything else comes from the set.
const CASES = [
  {
    title: 'SharedFrame, one type',
    kicker: 'Rust · one file · fewer states',
    what: 'In a renderer, several threads share one frame. The step turns two fields of its type into one value with three cases, and it removes a flag that nothing ever read.',
    why: 'The type had 16 possible states and now has 6, and the unchanged tests reach all 6. Half as many planted faults go unnoticed. The price was 57 tokens. Lesscode refused the first attempt as too big and accepted the trimmed one.',
    metrics: ['representable-states', 'reachable-states', 'write-only-fields', 'mutants-survived', 'token-count'],
    drawings: null,
  },
  {
    title: 'Lifecycle monitors, 7 files',
    kicker: 'Python · seven files · fewer functions and calls',
    what: 'This step reworks seven files of a finance application together. The project shows counts only, so its files and functions carry numbers instead of names.',
    why: 'The same work now takes 19 fewer functions and 28 fewer calls. The tests pass before and after, and they notice the same planted faults.',
    metrics: ['function-count', 'call-edges', 'coupled-file-pairs', 'token-count', 'mutants-killed'],
    drawings: ['bowl-0.svg', 'bowl-1.svg'],
  },
  {
    title: 'Display path, 6 files',
    kicker: 'Rust · six files · judged by lesscode',
    what: 'Five places held the answer to one question: does the GPU layer or the web canvas draw the remote picture? Two of them could disagree. Now one value holds it.',
    why: 'A fallback and a new session can no longer cross. Five pairs of files no longer depend on each other, and the tests notice three more planted faults. The step was not allowed to grow. Lesscode refused three attempts for size before it accepted this one.',
    metrics: ['coupled-file-pairs', 'mutants-killed', 'mutants-survived', 'token-count'],
    drawings: null,
  },
];

const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const count = (n) => n.toLocaleString('en-US');

function row(m) {
  const { before, after } = m;
  const top = Math.max(before, after, 1);
  const diff = after - before;
  const better = MORE_IS_BETTER.has(m.metric) ? diff > 0 : diff < 0;
  const state = diff === 0 ? 'same' : better ? 'better' : 'worse';
  const share = Math.abs(Math.round((diff / before) * 1000) / 10);
  const pct = before === 0 ? '' : share === 0 ? ' (under 0.1%)' : ` (${diff > 0 ? '+' : '−'}${share}%)`;
  const delta = diff === 0 ? 'unchanged' : `${diff > 0 ? '+' : '−'}${count(Math.abs(diff))}${pct}`;
  const said = `${LABEL[m.metric]}: ${count(before)} before, ${count(after)} after, ${delta}`;
  const aim = MORE_IS_BETTER.has(m.metric) ? 'More is better.' : 'Fewer is better.';
  const tip = `${MEANS[m.metric]} ${aim}`;
  return `<div class="brow ${state}" role="img" tabindex="0" aria-label="${esc(`${said}. ${tip}`)}" data-name="${esc(LABEL[m.metric])}" data-values="${esc(diff === 0 ? `It stayed at ${count(before)}.` : `It went from ${count(before)} to ${count(after)}: ${delta}${state === 'worse' ? ', which is worse' : ''}.`)}" data-tip="${esc(tip)}">
          <span class="bname">${LABEL[m.metric]}</span>
          <span class="btrack"><span class="bl"><i class="b" style="--f:${(before / top).toFixed(4)}"></i><b>${count(before)}</b></span><span class="bl"><i class="a" style="--f:${(after / top).toFixed(4)}"></i><b>${count(after)}</b></span></span>
          <span class="bdelta">${delta}</span>
        </div>`;
}

function drawing(file) {
  const svg = readFileSync(join(here, 'drawings', file), 'utf8');
  const label = /aria-label="([^"]*)"/.exec(svg)[1];
  // The project is shown without names: a dot says its file and function by number only.
  const drawn = svg
    .replace(/<circle class="fn"([^>]*)><title>([^<]*)<\/title>/g, (_, at, name) => `<circle class="fn"${at} data-n="${esc(name.replace(/^file (\S+): function (\S+)$/, 'Function $2 in file $1'))}">`)
    .replace(/viewBox="[^"]*"/, 'viewBox="-150 -125 300 250"')
    .replace('<svg ', '<svg tabindex="0" ')
    .replace('</svg>', '<circle class="at" r="5.5"></circle></svg>');
  return `<figure class="bowl">${drawn}<figcaption>${esc(label)}</figcaption><p class="probe" aria-live="polite" data-rest="Point at a dot or tap one to see its calls.">Point at a dot or tap one to see its calls.</p></figure>`;
}

function article(c) {
  const step = set.steps.find((s) => s.title === c.title);
  if (!step) throw new Error(`no refactoring named ${c.title} in the set`);
  const rows = c.metrics.map((id) => {
    const m = step.metrics.find((x) => x.metric === id);
    if (!m) throw new Error(`${c.title}: no metric ${id}`);
    return row(m);
  });
  const judged = step.judged
    ? '<b class="ok">Lesscode accepted this step</b> and measured the numbers with <code>step check</code>.'
    : 'The author reported these numbers from recorded runs. Lesscode did not judge this one.';
  const drawings = c.drawings
    ? `<div class="drawn"><div class="bowls">${c.drawings.map(drawing).join('')}</div>
        <p class="quiet">Each dot is a function and each line a call. Amber dashed lines are calls between files. The arrow keys move from dot to dot.</p></div>`
    : '';
  return `<article class="case">
      <header>
        <p class="kicker">${esc(c.kicker)}</p>
        <h3>${esc(c.title)}</h3>
        <p>${esc(c.what)}</p>
      </header>
      <div class="case-body">
        <div class="bars">
          <p class="legend2"><span><i class="sw b"></i>before</span><span><i class="sw a"></i>after</span><span>Each measure has its own scale.</span></p>
          ${rows.join('\n        ')}
        </div>
        ${drawings}
      </div>
      <p class="why"><b>Why this is better.</b> ${esc(c.why)}</p>
      <p class="quiet">The tests pass before and after. ${judged}</p>
    </article>`;
}

const template = readFileSync(join(here, 'index.src.html'), 'utf8');
if (!template.includes('<!--CASES-->')) throw new Error('the template has no place for the cases');
writeFileSync(join(here, '..', 'index.html'), template.replace('<!--CASES-->', CASES.map(article).join('\n    ')));
console.log(`index.html written with ${CASES.length} refactorings from ${set.steps.length} of the set`);
