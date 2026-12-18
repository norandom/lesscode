import inspector from 'node:inspector';
import {createHash} from 'node:crypto';
import {readFileSync, writeFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';

const source = '/trial/yocto-queue-1.1.1/index.js';
const url = pathToFileURL(source).href;
const session = new inspector.Session();
session.connect();
const post = (method, params = {}) => new Promise((resolve, reject) => session.post(method, params, (error, value) => error ? reject(error) : resolve(value)));
const scripts = [];
const pauses = [];
session.on('Debugger.scriptParsed', ({params}) => {
  if (params.url === url) scripts.push({scriptId: params.scriptId, url: params.url});
});
session.on('Debugger.paused', ({params}) => {
  const frame = params.callFrames[0];
  pauses.push({functionName: frame.functionName, scriptId: frame.location.scriptId, lineNumber: frame.location.lineNumber, columnNumber: frame.location.columnNumber});
  session.post('Debugger.resume');
});
await post('Debugger.enable');
const breakpoint = await post('Debugger.setBreakpointByUrl', {url, lineNumber: 24});
const {default: Queue} = await import(url);
const empty = new Queue();
const emptyState = {peek: empty.peek() === undefined ? {tag: 'undefined'} : {tag: 'value', value: empty.peek()}, size: empty.size, values: [...empty].map(value => value === undefined ? {tag: 'undefined'} : {tag: 'value', value})};
const occupied = new Queue();
occupied.enqueue(undefined);
const occupiedState = {peek: occupied.peek() === undefined ? {tag: 'undefined'} : {tag: 'value', value: occupied.peek()}, size: occupied.size, values: [...occupied].map(value => value === undefined ? {tag: 'undefined'} : {tag: 'value', value})};
const inspected = [];
for (const script of scripts) {
  const {scriptSource} = await post('Debugger.getScriptSource', {scriptId: script.scriptId});
  inspected.push({...script, sha256: createHash('sha256').update(scriptSource).digest('hex')});
}
const fileHash = createHash('sha256').update(readFileSync(source)).digest('hex');
const result = {source, fileHash, breakpoint, scripts: inspected, pauses, empty: emptyState, occupied: occupiedState};
writeFileSync('/trial/result.json', JSON.stringify(result, null, 2) + '\n');
console.log(JSON.stringify({fileHash, scripts: inspected, pauses, empty: emptyState, occupied: occupiedState}, null, 2));
session.disconnect();
