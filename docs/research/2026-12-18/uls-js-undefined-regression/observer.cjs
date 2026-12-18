const inspector = require('node:inspector');
const {createHash} = require('node:crypto');
const {appendFileSync, readFileSync} = require('node:fs');
const {pathToFileURL} = require('node:url');
const source = process.env.LESSCODE_SOURCE;
const url = pathToFileURL(source).href;
const session = new inspector.Session();
session.connect();
const emit = row => appendFileSync('/trial/events.jsonl', JSON.stringify({pid: process.pid, ...row}) + '\n');
const lines = [24, 27, 28, 30, 31, 34];
session.on('Debugger.scriptParsed', ({params}) => {
  if (params.url !== url) return;
  session.post('Debugger.getScriptSource', {scriptId: params.scriptId}, (error, value) => {
    emit({kind: 'parsed', scriptId: params.scriptId, url: params.url,
      sha256: error ? null : createHash('sha256').update(value.scriptSource).digest('hex'), error: error && String(error)});
  });
});
session.on('Debugger.paused', ({params}) => {
  const frame = params.callFrames[0];
  session.post('Debugger.evaluateOnCallFrame', {callFrameId: frame.callFrameId,
    expression: '({size: this.#size, head: Boolean(this.#head), tail: Boolean(this.#tail), inputType: typeof value})',
    returnByValue: true}, (error, value) => {
    emit({kind: 'state', scriptId: frame.location.scriptId, functionName: frame.functionName,
      lineNumber: frame.location.lineNumber, columnNumber: frame.location.columnNumber,
      state: error ? null : value.result.value,
      error: error ? String(error) : value.exceptionDetails && value.exceptionDetails.text});
    session.post('Debugger.resume');
  });
});
session.post('Debugger.enable', {}, error => {
  if (error) return emit({kind: 'error', stage: 'enable', error: String(error)});
  for (const lineNumber of lines) {
    session.post('Debugger.setBreakpointByUrl', {url, lineNumber}, (error, value) => {
      if (error) emit({kind: 'error', stage: 'breakpoint', lineNumber, error: String(error)});
      else emit({kind: 'armed', lineNumber, breakpointId: value.breakpointId, url,
        fileSha256: createHash('sha256').update(readFileSync(source)).digest('hex')});
    });
  }
});
