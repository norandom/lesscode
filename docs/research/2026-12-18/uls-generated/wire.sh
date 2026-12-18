set -eu
cd "$W/source/native/src"
cat "$K/amplify.rs" >> inventory.rs
sed -i '/^pub enum DeconvoluteCommand {/a\    Amplify { root: PathBuf, lang: String, name: String, review: Option<String> },
 /^pub fn run(cmd: DeconvoluteCommand)/a\    if let DeconvoluteCommand::Amplify { root, lang, name, review } = \&cmd {\n        emit_json(\&entry::inventory::amplify(root, lang, name, review.as_deref())?, None)?;\n        return Ok(0);\n    }
 /^    match cmd {/a\        DeconvoluteCommand::Amplify { .. } => unreachable!(),
' cli_deconvolute.rs
