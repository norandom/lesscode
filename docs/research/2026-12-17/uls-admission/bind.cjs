const ts = require('/trial/tools/node_modules/typescript');
const fs = require('node:fs'), path = require('node:path'), assert = require('node:assert/strict');
const read = f => fs.readFileSync(f, 'utf8');
const sha = data => require('node:crypto').createHash('sha256').update(data).digest('hex');
const bin = JSON.parse(read('package.json')).bin.uuid;
const entry = read(bin);
assert.equal(entry, read('src/bin/uuid'));
function target(code) {
  const lines = code.trimEnd().split('\n');
  if (lines.shift() !== '#!/usr/bin/env node') return null;
  if (lines.length === 2 && ['process.argv = process.argv.map(value => value.trim());',
      'process.argv[3] = process.argv[3].trim();'].includes(lines[0])) lines.shift();
  if (lines.length !== 1 || !["import '../uuid-bin.js';", "await import('../uuid-bin.js');"].includes(lines[0])) return null;
  return path.resolve(path.dirname(bin), lines[0].split("'")[1]);
}
assert.equal(target("#!/usr/bin/env node\nawait import(process.env.MOD || '../uuid-bin.js');"), null);
const handler = target(entry);
assert(handler);
const cfg = ts.getParsedCommandLineOfConfigFile('tsconfig.esm.json',
  {typeRoots: ['/trial/tools/node_modules/@types'], noEmitOnError: true}, ts.sys);
assert(cfg.fileNames.length < 64);
const host = ts.createCompilerHost(cfg.options), original = host.readFile;
const shadow = path.resolve('src/other.ts'), rebound = process.argv[2] === 'rebound';
host.fileExists = f => f === shadow || ts.sys.fileExists(f);
host.readFile = f => f === shadow ? read('src/v5.ts') : rebound && f.endsWith('/src/uuid-bin.ts')
  ? original(f).replace("'./v5.js'", "'./other.js'") : original(f);
const program = ts.createProgram([...cfg.fileNames, shadow], cfg.options, host);
const checker = program.getTypeChecker(), emitted = {};
const result = program.emit(undefined, (file, data, bom, err, sources) => {
  if (file.endsWith('.js')) emitted[path.resolve(file)] = {source: sources[0].fileName, hash: sha(data), data};
});
assert(!result.emitSkipped, result.diagnostics.map(d => d.messageText).join('\n'));
const {source, hash} = emitted[handler];
assert.equal(source, path.resolve('src/uuid-bin.ts'));
const barrel = program.getSourceFile(path.resolve('src/index.ts'));
assert(barrel.statements[0].isTypeOnly && !emitted[path.resolve('dist/esm/index.js')].data.includes('types.js'));
const calls = [];
for (const f of program.getSourceFiles().filter(f => f.fileName.startsWith(path.resolve('src') + '/'))) {
  function visit(n) {
    if (ts.isCallExpression(n) && n.expression.getText(f) === 'v5') {
      const symbol = checker.getAliasedSymbol(checker.getSymbolAtLocation(n.expression));
      const bodies = symbol.declarations.filter(d => ts.isFunctionDeclaration(d) && d.body);
      assert.equal(bodies.length, 1);
      const body = bodies[0], owner = body.getSourceFile();
      calls.push([path.relative('.', f.fileName), f.getLineAndCharacterOfPosition(n.getStart()).line + 1,
        path.relative('.', owner.fileName), owner.getLineAndCharacterOfPosition(body.getStart()).line + 1]);
    }
    ts.forEachChild(n, visit);
  }
  visit(f);
}
const main = calls.filter(c => c[0] === path.relative('.', source));
assert.equal(main.length, 1);
const tests = calls.filter(c => c[0].includes('/test/') && c.slice(2).join() === main[0].slice(2).join());
assert.equal(main[0][2], rebound ? 'src/other.ts' : 'src/v5.ts');
assert.equal(tests.some(c => c[0] === 'src/test/v35.test.ts'), !rebound);
console.log(JSON.stringify({bin,source,hash,calls,tests,version:ts.version,roots:cfg.fileNames.length}));
