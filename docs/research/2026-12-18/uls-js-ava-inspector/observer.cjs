const inspector = require('node:inspector');
const {createHash} = require('node:crypto');
const {appendFileSync, readFileSync} = require('node:fs');
const {pathToFileURL} = require('node:url');
const source = process.env.LESSCODE_SOURCE;
const url = pathToFileURL(source).href;
const session = new inspector.Session();
session.connect();
const emit = row => appendFileSync('/trial/events.jsonl', JSON.stringify({pid: process.pid, ...row}) + '\n');
session.on('Debugger.scriptParsed', ({params}) => {
  if (params.url !== url) return;
  session.post('Debugger.getScriptSource', {scriptId: params.scriptId}, (error, value) => {
    emit({kind: 'parsed', scriptId: params.scriptId, url: params.url,
      sha256: error ? null : createHash('sha256').update(value.scriptSource).digest('hex'),
      error: error && String(error)});
  });
});
session.on('Debugger.paused', ({params}) => {
  const frame = params.callFrames[0];
  emit({kind: 'pause', scriptId: frame.location.scriptId, functionName: frame.functionName,
    lineNumber: frame.location.lineNumber, columnNumber: frame.location.columnNumber});
  session.post('Debugger.resume');
});
session.post('Debugger.enable', {}, error => {
  if (error) return emit({kind: 'error', stage: 'enable', error: String(error)});
  session.post('Debugger.setBreakpointByUrl', {url, lineNumber: 24}, (error, value) => {
    if (error) emit({kind: 'error', stage: 'breakpoint', error: String(error)});
    else emit({kind: 'armed', breakpointId: value.breakpointId, url,
      fileSha256: createHash('sha256').update(readFileSync(source)).digest('hex')});
  });
});
