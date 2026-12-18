const Module = require('module');
const fs = require('fs');
const crypto = require('crypto');
const original = Module._load;
Module._load = function(request, parent, isMain) {
  const resolved = Module._resolveFilename(request, parent, isMain);
  if (/\/dist\/lib\/(Queue|PriorityQueue|index)\.js$/.test(resolved)) {
    const sha = crypto.createHash('sha256').update(fs.readFileSync(resolved)).digest('hex');
    process.stderr.write('LOAD ' + resolved + ' ' + sha + '\n');
  }
  const result = original.apply(this, arguments);
  if (/\/dist\/lib\/index\.js$/.test(resolved)) {
    const q = require.cache[require.resolve('./source/dist/lib/Queue.js')].exports.default;
    const pq = require.cache[require.resolve('./source/dist/lib/PriorityQueue.js')].exports.default;
    process.stderr.write('EXPORT_BINDING queue=' + (result.Queue === q) + ' priority=' + (result.Queue === pq) + '\n');
  }
  return result;
};
