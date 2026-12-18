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
  return original.apply(this, arguments);
};
