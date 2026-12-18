const inspector = require('node:inspector');
const Module = require('node:module');
const {createHash} = require('node:crypto');
const {readFileSync, appendFileSync} = require('node:fs');
const {pathToFileURL} = require('node:url');
const root = process.env.LESSCODE_TS_ROOT;
const files = ['Queue', 'PriorityQueue'].map(name => {
  const path = `${root}/dist/lib/${name}.js`;
  const lines = readFileSync(path, 'utf8').split('\n');
  const hits = lines.flatMap((line, i) => line.includes(`${name}.prototype.dequeue = function () {`) ? [i] : []);
  if (hits.length !== 1) throw Error(`${name}: ambiguous emitted dequeue`);
  return {name, path, url: pathToFileURL(path).href, lineNumber: hits[0] + 1,
    sha256: createHash('sha256').update(readFileSync(path)).digest('hex')};
});
const byUrl = new Map(files.map(file => [file.url, file]));
const events = `${root}/../events.jsonl`;
const emit = row => appendFileSync(events, JSON.stringify({pid: process.pid, ...row}) + '\n');
const session = new inspector.Session();
session.connect();
session.on('Debugger.scriptParsed', ({params}) => {
  const file = byUrl.get(params.url);
  if (!file) return;
  session.post('Debugger.getScriptSource', {scriptId: params.scriptId}, (error, value) => {
    emit({kind: 'parsed', name: file.name, scriptId: params.scriptId, url: params.url,
      sha256: error ? null : createHash('sha256').update(value.scriptSource).digest('hex'), error: error && String(error)});
  });
});
session.on('Debugger.paused', ({params}) => {
  const frame = params.callFrames[0];
  emit({kind: 'pause', scriptId: frame.location.scriptId, functionName: frame.functionName,
    lineNumber: frame.location.lineNumber});
  session.post('Debugger.resume');
});
session.post('Debugger.enable', {}, error => {
  if (error) return emit({kind: 'error', stage: 'enable', error: String(error)});
  for (const file of files) session.post('Debugger.setBreakpointByUrl', {url: file.url, lineNumber: file.lineNumber}, (error, value) => {
    emit(error ? {kind: 'error', stage: 'breakpoint', name: file.name, error: String(error)}
      : {kind: 'armed', name: file.name, url: file.url, lineNumber: file.lineNumber, sha256: file.sha256, breakpointId: value.breakpointId});
  });
});
const original = Module._load;
Module._load = function(request, parent, isMain) {
  const result = original.apply(this, arguments);
  const resolved = Module._resolveFilename(request, parent, isMain);
  if (resolved === `${root}/dist/lib/index.js`) {
    const queue = require.cache[`${root}/dist/lib/Queue.js`]?.exports.default;
    const priority = require.cache[`${root}/dist/lib/PriorityQueue.js`]?.exports.default;
    emit({kind: 'export', queue: result.Queue === queue, priority: result.Queue === priority,
      barrelSha256: createHash('sha256').update(readFileSync(resolved)).digest('hex')});
  }
  return result;
};
