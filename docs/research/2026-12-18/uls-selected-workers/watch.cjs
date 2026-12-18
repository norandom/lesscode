// Read script text and both stack locations from the AVA worker.
const inspector = require('node:inspector');
const {createHash} = require('node:crypto');
const {appendFileSync, readFileSync} = require('node:fs');
const {pathToFileURL} = require('node:url');
const {threadId} = require('node:worker_threads');
const session = new inspector.Session();
const files = ['index.js', 'test.js', 'namesake.js'];
const urls = files.map(file => pathToFileURL(process.cwd() + '/' + file).href);
const emit = row => appendFileSync(process.env.EVENTS, JSON.stringify({
  ...row, pid: process.pid, threadId, attempt: process.env.ATTEMPT
}) + '\n');
session.connect();
session.on('Debugger.scriptParsed', ({params: p}) => {
  const pos = urls.indexOf(p.url);
  if (pos < 0) return;
  session.post('Debugger.getScriptSource', {scriptId: p.scriptId}, (err, v) => {
    if (err) throw err;
    emit({kind: 'loaded', script: p.scriptId, file: files[pos],
          sha: createHash('sha256').update(v.scriptSource).digest('hex')});
  });
});
session.on('Debugger.paused', ({params: p}) => {
  const [callee, caller] = p.callFrames;
  session.post('Debugger.evaluateOnCallFrame', {callFrameId: callee.callFrameId,
    expression: '[Boolean(this.#head), Boolean(this.#tail), this.#size, value]',
    returnByValue: true}, (err, v) => {
    if (err || v.exceptionDetails) throw err || Error(v.exceptionDetails.text);
    emit({kind: 'state', script: callee.location.scriptId, line: callee.location.lineNumber + 1,
          method: callee.functionName, caller: caller.location.lineNumber + 1,
          test: caller.location.scriptId, state: v.result.value});
    session.post('Debugger.resume');
  });
});
session.post('Debugger.enable', {}, err => {
  if (err) throw err;
  const lines = readFileSync('index.js', 'utf8').split('\n');
  const start = lines.findIndex(line => line.includes('enqueue(value) {'));
  const stop = lines.findIndex(line => line.includes('this.#size++'));
  if (start < 0 || stop < start) throw Error('missing method');
  lines.forEach((s, lineNumber) => {
    if (lineNumber <= start || lineNumber > stop || !s.trim().endsWith(';')) return;
    session.post('Debugger.setBreakpointByUrl', {url: urls[0], lineNumber}, error => {
      if (error) throw error;
    });
  });
});
