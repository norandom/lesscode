const inspector = require('node:inspector');
const {createHash} = require('node:crypto');
const {readFileSync, appendFileSync} = require('node:fs');
const {pathToFileURL} = require('node:url');
const root = process.env.LESSCODE_TS_ROOT;
const output = `${root}/../events.jsonl`;
const emit = row => appendFileSync(output, JSON.stringify({pid: process.pid, ...row}) + '\n');
const specs = [
  ['queue-entry', 'Queue', 'Queue.prototype.dequeue = function () {', 1],
  ['queue-after', 'Queue', '            return el;', 0],
  ['priority-entry', 'PriorityQueue', 'PriorityQueue.prototype.dequeue = function () {', 1],
  ['helper-entry', 'LinkedList', 'LinkedList.prototype.removeElementAtIndex = function (index) {', 1]
];
const sites = specs.map(([site, name, needle, shift]) => {
  const path = `${root}/dist/lib/${name}.js`;
  const bytes = readFileSync(path);
  const lines = bytes.toString().split('\n');
  const hits = lines.flatMap((line, i) => line.includes(needle) ? [i] : []);
  if (hits.length !== 1) throw Error(`${site}: ambiguous emitted line (${hits.length})`);
  return {site, name, url: pathToFileURL(path).href, lineNumber: hits[0] + shift,
    sha256: createHash('sha256').update(bytes).digest('hex')};
});
const urlToName = new Map(sites.map(s => [s.url, s.name]));
const scriptById = new Map();
const session = new inspector.Session();
session.connect();
session.on('Debugger.scriptParsed', ({params}) => {
  const name = urlToName.get(params.url);
  if (!name) return;
  scriptById.set(params.scriptId, name);
  session.post('Debugger.getScriptSource', {scriptId: params.scriptId}, (error, value) => {
    emit({kind: 'parsed', name, scriptId: params.scriptId, url: params.url,
      sha256: error ? null : createHash('sha256').update(value.scriptSource).digest('hex'),
      error: error && String(error)});
  });
});
session.on('Debugger.paused', ({params}) => {
  const frame = params.callFrames[0];
  const parsedName = scriptById.get(frame.location.scriptId);
  const site = sites.find(s => s.lineNumber === frame.location.lineNumber &&
    s.name === parsedName);
  if (!site) {
    emit({kind: 'unexpected-pause', functionName: frame.functionName,
      lineNumber: frame.location.lineNumber, url: frame.url,
      scriptId: frame.location.scriptId, parsedName});
    return session.post('Debugger.resume');
  }
  const expression = site.site === 'helper-entry'
    ? '({n:this.nElements,head:this.firstNode===null?null:this.firstNode.element,index:index})'
    : '({n:this.list.nElements,head:this.list.firstNode===null?null:this.list.firstNode.element})';
  session.post('Debugger.evaluateOnCallFrame', {callFrameId: frame.callFrameId,
    expression, returnByValue: true}, (error, value) => {
    emit({kind: 'pause', site: site.site, name: site.name, scriptId: frame.location.scriptId,
      functionName: frame.functionName, lineNumber: frame.location.lineNumber,
      state: error || value.exceptionDetails ? null : value.result.value,
      error: error ? String(error) : value.exceptionDetails ?
        value.exceptionDetails.text : null});
    session.post('Debugger.resume');
  });
});
session.post('Debugger.enable', {}, error => {
  if (error) return emit({kind: 'error', stage: 'enable', error: String(error)});
  for (const site of sites) {
    session.post('Debugger.setBreakpointByUrl', {url: site.url, lineNumber: site.lineNumber}, (error, value) => {
      emit(error ? {kind: 'error', site: site.site, error: String(error)}
        : {kind: 'armed', ...site, breakpointId: value.breakpointId});
    });
  }
});
