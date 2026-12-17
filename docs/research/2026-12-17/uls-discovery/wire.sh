set -eu
cd "$W/source/native/src"
cat "$K/leads.rs" >> inventory.rs
sed -i '/^pub enum DeconvoluteCommand {/a\    Leads { root: PathBuf, lang: String, name: String, review: Option<String> },
 /^pub fn run(cmd: DeconvoluteCommand)/a\    if let DeconvoluteCommand::Leads { root, lang, name, review } = \&cmd {\n        emit_json(\&entry::inventory::leads(root, lang, name, review.as_deref())?, None)?;\n        return Ok(0);\n    }
 /^    match cmd {/a\        DeconvoluteCommand::Leads { .. } => unreachable!(),
' cli_deconvolute.rs
