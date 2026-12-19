// Build against the same native library as the installed binary.
// Reuse the production clean parser and the actual step plan configuration reader.
use lesscode_core::adapters::driver::{
    config::RunConfig,
    tree::{parse_clean, position, walk},
};
use std::{env, fs, path::Path};
fn main() -> Result<(), String> {
    let a: Vec<_> = env::args().collect();
    if a[1] == "plan" {
        let c = RunConfig::read(Path::new(&a[2]))?;
        for file in c.files {
            println!("source\t{file}");
        }
        for test in c.test_paths {
            println!("test\t{test}");
        }
        return Ok(());
    }
    for f in &a[2..] {
        let text = fs::read_to_string(f).map_err(|e| e.to_string())?;
        let root = parse_clean(f, &text, &a[1])?;
        for n in walk(&root.root()) {
            if !n.is_named() {
                continue;
            }
            let (line, col, _, _) = position(&n);
            let name = n
                .field("name")
                .map(|v| v.text().into_owned())
                .unwrap_or_default();
            println!(
                "{}\t{}\t{}\t{}\t{}\t{}\t{}",
                f,
                n.kind(),
                n.range().start,
                n.range().end,
                line,
                col,
                name.replace(['\n', '\r', '\t'], " ")
            );
        }
    }
    Ok(())
}
