import { registerHooks } from 'node:module';
import { appendFileSync, readFileSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { relative } from 'node:path';
registerHooks({
  load(url, context, next) {
    const result = next(url, context);
    if (url.startsWith('file:')) {
      const file = relative(process.cwd(), fileURLToPath(url));
      if (process.env.SUBSTITUTE === file) result.source = result.source.toString()+"\n";
      const digest = data => createHash('sha256').update(data).digest('hex');
      appendFileSync(process.env.TRACE, JSON.stringify([file, digest(readFileSync(file)),
        result.source == null ? null : digest(result.source), process.argv.slice(2)]) + '\n');
    }
    return result;
  }
});
