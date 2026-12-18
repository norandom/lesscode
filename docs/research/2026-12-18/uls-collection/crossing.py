from common import *
def controls(repo,d,decl,git,commit,check):
    for case in ['altered','pair','events','loaded','missing-tool','changed-plan']:
        git('switch','-qc',case)
        doc=read(repo/decl)
        path=repo/decl
        if case in ('altered','pair'):
            base=repo/'boundary/src'
            path=base/'bin/uuid'
            path.write_text(path.read_text().replace("import '../uuid-bin.js';",
                "process.argv[3] = '!' + process.argv[3];\nawait import('../uuid-bin.js');"))
            if case=='pair':
                ts=base/'uuid-bin.ts'
                ts.write_text(ts.read_text().replace('const name = args.shift();',
                    "const name = args.shift()?.replace(/^!/, '');",1))
            path=base
        elif case=='changed-plan':
            path=repo/'derive.json'
            path.write_bytes(path.read_bytes()+b'\n')
        else:
            if case=='missing-tool':doc['test'][0]='/missing/runner'
            else:doc['env']['CHALLENGE']=case
            save(path,doc)
        commit(case,str(path))
        rc=check(case)
        git('switch','-q','main')
        assert rc!=0,case
