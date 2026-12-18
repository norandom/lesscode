import {createHash} from 'node:crypto';
import {readFileSync, appendFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';

export async function load(url, context, defaultLoad) {
  const result = await defaultLoad(url, context);
  if (url === pathToFileURL(process.env.LESSCODE_SOURCE).href) {
    const sha256 = createHash('sha256').update(readFileSync(process.env.LESSCODE_SOURCE)).digest('hex');
    appendFileSync('/trial/loader-events.jsonl', JSON.stringify({pid: process.pid, url, sha256}) + '\n');
  }
  return result;
}
