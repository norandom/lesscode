"""Research-only public check evidence branch after R397."""

import os
from pathlib import Path

check = Path(os.environ["A"]) / "check.rs"
source = check.read_text()
needle = "                verdict.partial = partial;\n"
assert source.count(needle) == 1
source = source.replace(needle, needle + '''                if let Some(shared)=&verdict.partial {
                    let doc=serde_json::json!({"receipt":"step-partial-evidence-v1",
                        "run":verdict.run,"status":"partial","shared":shared});
                    let path=context.repo.join(&context.declaration.outputs.evidence);
                    crate::adapters::driver::cli::emit_json(&doc,Some(&path))?;
                }
''')
check.write_text(source)
