set -eu
cd "$W/source/native/src"
cp "$K/probe.rs" .
sed -i '1i #[path="probe.rs"]\npub(super) mod probe;' entry.rs
sed -i '1,4s@^//!@//@' entry.rs
sed -i '/^pub enum DeconvoluteCommand {/a\    Probe { root: PathBuf, request: PathBuf },
 /^pub fn run(cmd: DeconvoluteCommand)/a\    if let DeconvoluteCommand::Probe { root, request } = \&cmd {\n        emit_json(\&entry::probe::plan(root,request)?, None)?;\n        return Ok(0);\n    }
 /^    match cmd {/a\        DeconvoluteCommand::Probe { .. } => unreachable!(),
' cli_deconvolute.rs
cd step
python3 - <<'PY'
from pathlib import Path
p=Path('check_runs.rs')
s=p.read_text().replace('let done = process::run(&criterion.command, tree, &declaration.env, limit);','''let mut env=declaration.env.clone();
        if let Some(id)=&verdict.run {env.insert("ULS_RUN".to_owned(),id.clone());}
        let done = process::run(&criterion.command, tree, &env, limit);''').replace('c.capture(context, tree, fresh)','c.capture(context, tree, fresh, verdict.run.as_deref())')
p.write_text(s)
p=Path('observation.rs')
s=p.read_text().replace('fresh: bool)', 'fresh: bool, run:Option<&str>)').replace('        Some(json!({"expected": expected, "actual": actual}))','''        let mut pair=json!({"expected":expected,"actual":actual});
        if self.report=="native-probe.json" {
            let w=&report["worker"];
            if !self.select_run || w["run"]!=run? || w["events"]!=actual
                || !w["pid"].is_u64() || w["artifacts"].as_object()?.len()!=3 {return None;}
            pair["worker"]=w.clone();
        }
        Some(pair)''').replace('let rows = json!', 'let mut rows = json!').replace('        if e["criteria"] != rows {','''        if self.report=="native-probe.json" {
            let w=&e["criteria"][0]["observation"]["worker"];
            if !self.select_run || w["run"]!=v["run"] || w["events"]!=expected
               || !w["pid"].is_u64() || w["artifacts"].as_object().map(|m|m.len())!=Some(3) {
                return Err("unbound probe".into());
            }
            rows[0]["observation"]["worker"]=w.clone();
        }
        if e["criteria"] != rows {''')
p.write_text(s)
PY
