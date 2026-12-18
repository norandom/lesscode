import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

const source = resolve(process.argv[2], 'index.js');
const url = pathToFileURL(source).href;
const sha256 = createHash('sha256').update(readFileSync(source)).digest('hex');
const Queue = (await import(url)).default;
const tag = value => value === undefined ? {kind: 'undefined'} : {kind: 'value', value};
const describe = queue => ({size_before: queue.size, peek: tag(queue.peek()),
  iterable: [...queue].map(tag), dequeue: tag(queue.dequeue()), size_after: queue.size});
const empty = describe(new Queue());
const withUndefined = new Queue();
withUndefined.enqueue(undefined);
console.log(JSON.stringify({url, sha256, empty, with_undefined: describe(withUndefined)}, null, 2));
