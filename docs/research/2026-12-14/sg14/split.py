"""Split the R243 extractor from its observer driver before applying the SG14 patch."""
from pathlib import Path

source = Path("lower/src/main.rs")
model, driver = source.read_text().split("fn read(", 1)
model = model.replace("use sha2::{Digest, Sha256};\n", "")
model = model.replace("use std::{collections::BTreeMap, fs};", "use std::collections::BTreeMap;")
for declaration in ("fn extract(", "struct Plan {", "fn smt("):
    model = model.replace(declaration, "pub " + declaration)
source.with_name("lib.rs").write_text(model)
source.write_text("use serde_json::{json, Value};\nuse sha2::{Digest,Sha256};\n"
                  "use std::fs;\nuse sg6_lower::extract;\nfn read(" + driver)
