// The compiler supplies the output path and contents to this callback.
const ts = require('/trial/tools/node_modules/typescript');
const fs = require('node:fs');
const { relative } = require('node:path');
const { createHash, randomUUID } = require('node:crypto');
const manifest = 'dist/.emit.json';
fs.rmSync(manifest, { force: true });
const args = ts.parseCommandLine(process.argv.slice(2));
if (args.errors.length) throw Error(JSON.stringify(args.errors));
const program = ts.createProgram(args.fileNames, args.options);
const record = {
    id: randomUUID(), cwd: process.cwd(), roots: args.fileNames,
    compiler: ts.version, started: Date.now(), tests: {}
};
const result = program.emit(undefined, (name, data, bom) => {
    const file = relative(process.cwd(), name);
    const bytes = Buffer.from((bom ? '\uFEFF' : '') + data);
    if (file.endsWith('.test.js')) {
        if (Object.hasOwn(record.tests, file)) throw Error('Repeated output ' + file);
        record.tests[file] = createHash('sha256').update(bytes).digest('hex');
    }
    fs.mkdirSync(require('node:path').dirname(file), { recursive: true });
    fs.writeFileSync(file, bytes);
});
if (result.emitSkipped || result.diagnostics.length) {
    for (const diagnostic of result.diagnostics)
        console.error(ts.flattenDiagnosticMessageText(diagnostic.messageText, '\n'));
    process.exit(1);
}
record.ended = Date.now();
const json = JSON.stringify(record);
fs.writeFileSync(manifest, json);
fs.writeFileSync(process.env.EVIDENCE + '/' + record.id + '.json', json, {flag: 'wx'});
