//! Describe source roles and retain the nearest applicable configuration as evidence.
use super::{digest, BTreeMap, Capability, Path};
use crate::adapters::capabilities::language;
use serde::Serialize;
use serde_json::{json, Value};

#[derive(Serialize)]
pub struct Component {
    pub sha256: String,
    pub modules: Option<super::modules::Modules>,
    pub roles: Vec<&'static str>,
    pub language: Option<&'static str>,
    pub dialect: String,
    pub context: Vec<String>,
    pub module: Option<String>,
    pub conflict: Option<String>,
    pub operations: Value,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub targets: Option<Value>,
    #[serde(skip)]
    pub bytes: Vec<u8>,
}

type Files = BTreeMap<String, Vec<u8>>;

const REFERENCES: &[&str] = &[
    "package.json",
    "tsconfig.json",
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "Cargo.toml",
    "Cargo.lock",
    "pyproject.toml",
    "setup.cfg",
    "setup.py",
    "uv.lock",
    "requirements.txt",
    "pom.xml",
    "build.gradle",
    "build.gradle.kts",
    "settings.gradle",
    "Makefile",
    "build.rs",
];

fn context(path: &str, files: &Files) -> Vec<String> {
    Path::new(path)
        .ancestors()
        .skip(1)
        .flat_map(|p| {
            REFERENCES
                .iter()
                .map(move |name| p.join(name).to_string_lossy().replace('\\', "/"))
        })
        .filter(|s| files.contains_key(s))
        .collect()
}

fn package(data: &[u8]) -> Value {
    let Ok(value) = serde_json::from_slice::<Value>(data) else {
        return Value::Null;
    };
    if !value.is_object() {
        return Value::Null;
    }
    let mut targets = json!({});
    for key in [
        "name",
        "type",
        "main",
        "module",
        "bin",
        "exports",
        "scripts",
        "workspaces",
    ] {
        if let Some(v) = value.get(key) {
            targets[key] = v.clone();
        }
    }
    targets
}

fn target_fields(item: &toml_edit::Item, text: &str) -> Value {
    let fields = |table: &toml_edit::Table| {
        let mut result = json!({});
        for (key, value) in table.iter() {
            result[key] = value
                .as_str()
                .or_else(|| value.span().and_then(|span| text.get(span)))
                .into();
        }
        result
    };
    if let Some(tables) = item.as_array_of_tables() {
        return Value::Array(tables.iter().map(fields).collect());
    }
    item.as_table()
        .map(fields)
        .unwrap_or_else(|| json!({"gap":"expected a table"}))
}

fn build_targets(path: &str, text: &str) -> Option<Value> {
    let name = path.rsplit('/').next()?;
    if !REFERENCES.contains(&name) {
        return None;
    }
    if matches!(name, "Cargo.toml" | "pyproject.toml") {
        let Ok(doc) = toml_edit::Document::parse(text) else {
            return Some(json!({"gap":"invalid TOML"}));
        };
        let mut targets = json!({});
        for key in ["bin", "lib", "test", "example", "workspace", "build-system"] {
            if let Some(item) = doc.get(key) {
                targets[key] = target_fields(item, text);
            }
        }
        if let Some(scripts) = doc.get("project").and_then(|p| p.get("scripts")) {
            targets["scripts"] = target_fields(scripts, text);
        }
        return Some(targets);
    }
    if matches!(
        name,
        "Makefile"
            | "pom.xml"
            | "build.gradle"
            | "build.gradle.kts"
            | "settings.gradle"
            | "setup.cfg"
    ) {
        let leads: Vec<_> = text
            .lines()
            .enumerate()
            .filter(|(_, s)| {
                s.contains("target")
                    || s.contains("<module>")
                    || s.contains("mainClass")
                    || s.contains("sourceSets")
                    || s.contains("task ")
                    || s.starts_with("include")
                    || (name == "Makefile"
                        && !s.starts_with(char::is_whitespace)
                        && s.contains(':'))
            })
            .map(|(i, line)| json!({"line":i+1,"text":line}))
            .collect();
        return Some(json!({"leads":leads,"status":"unverified build directives"}));
    }
    None
}

fn bin(pkg: &Value, path: &str) -> bool {
    let same = |v: &Value| {
        v.as_str()
            .is_some_and(|s| s.strip_prefix("./").unwrap_or(s) == path)
    };
    same(&pkg["bin"]) || pkg["bin"].as_object().is_some_and(|m| m.values().any(same))
}

fn roles(path: &str, text: &str, source: bool, entry: bool) -> Vec<&'static str> {
    let name = path.rsplit('/').next().unwrap();
    let part = |choices: &[&str]| path.split('/').any(|item| choices.contains(&item));
    let mut result = Vec::new();
    if source {
        result.push("source");
    }
    if REFERENCES.contains(&name) {
        result.push("build or reference");
    }
    if entry
        || text.starts_with("#!")
        || matches!(name, "main.rs" | "__main__.py")
        || text.contains("static void main(")
    {
        result.push("entry");
    }
    if part(&["tests", "test", "__tests__"])
        || Path::new(name).file_stem().is_some_and(|s| s == "test")
        || name.starts_with("test_")
        || name.ends_with("_test.py")
        || name.contains(".test.")
        || name.contains(".spec.")
        || name.ends_with("Test.java")
        || text.contains("#[test]")
        || text.contains("#[cfg(test)]")
        || text.contains("@Test")
    {
        result.push("test");
    }
    if part(&["tools", "scripts", ".github", "tooling"]) || matches!(name, "build.rs" | "setup.py")
    {
        result.push("tooling");
    }
    if part(&["dist", "build", "out", "generated"])
        || name.ends_with(".map")
        || text.lines().take(3).any(|s| s.contains("@generated"))
    {
        result.push("generated candidate");
    }
    if result.is_empty() {
        result.push("unclassified");
    }
    result
}

fn mode(form: &str, pkg: Option<&Value>) -> Option<String> {
    match form {
        "mjs" | "mts" => Some("module".into()),
        "cjs" | "cts" => Some("commonjs".into()),
        "js" | "jsx" | "ts" | "tsx" | "node-entry" => Some(
            match pkg {
                None => "unknown",
                Some(p) if p.is_null() => "invalid package.json",
                Some(p) => match p.get("type") {
                    None => "unspecified",
                    Some(t) => t.as_str().unwrap_or("invalid package type"),
                },
            }
            .into(),
        ),
        _ => None,
    }
}

fn gap(form: &str, text: &str, module: Option<&str>, owner: Option<&str>) -> Option<String> {
    let reason = match form {
        "pyi" | "jsx" | "tsx" => "dialect needs a separate structural review",
        "js" | "cjs" | "mjs" | "node-entry" => match module {
            Some("commonjs")
                if text.lines().any(|l| {
                    l.trim().starts_with("export ") || l.trim().starts_with("import ")
                }) =>
            {
                "CommonJS conflicts with static ECMAScript module syntax"
            }
            Some("module" | "commonjs") => return None,
            _ => "unresolved package module mode",
        },
        _ => return None,
    };
    Some(format!(
        "{}: {reason}",
        owner.unwrap_or("no package context")
    ))
}

fn status(lang: Option<&str>, problem: Option<&str>, caps: &[Capability]) -> Value {
    let cap = caps.iter().find(|c| Some(c.language.name) == lang);
    let unavailable = cap.and_then(|c| c.unavailable.as_deref());
    let structural = if cap.is_none() || unavailable.is_some() {
        "unsupported"
    } else if problem.is_some() {
        "partial"
    } else {
        "supported"
    };
    json!({"analysis":structural,"measurement":structural,"mutation":structural,
        "reason":problem.or(unavailable).unwrap_or(if cap.is_none(){"no admitted grammar"}else{"pack available, clean parse required"}),
        "discovery":if lang.is_some(){"partial"}else{"unsupported"},
        "execution":"unverified","requires":"configured project command and runtime",
        "fallback":"inspect paths and references without execution"})
}

fn describe_one(
    path: &str,
    files: &Files,
    packages: &BTreeMap<&str, Value>,
    caps: &[Capability],
) -> Component {
    let bytes = &files[path];
    let text = std::str::from_utf8(bytes).unwrap_or("");
    let context = context(path, files);
    let owner = context
        .iter()
        .find(|s| packages.contains_key(s.as_str()))
        .map(String::as_str);
    let pkg = owner.map(|p| &packages[p]);
    let relative = owner
        .and_then(|p| p.strip_suffix("package.json"))
        .and_then(|p| path.strip_prefix(p));
    let entry = pkg.zip(relative).is_some_and(|(p, r)| {
        bin(p, r)
            || ["main", "module", "exports"].iter().any(|k| {
                p[k].as_str()
                    .is_some_and(|s| s.strip_prefix("./").unwrap_or(s) == r)
            })
    });
    let form = Path::new(path)
        .extension()
        .and_then(|s| s.to_str())
        .unwrap_or_else(|| {
            if text
                .lines()
                .next()
                .is_some_and(|s| s.starts_with("#!") && s.contains("node"))
            {
                "node-entry"
            } else {
                ""
            }
        });
    let lang = language(form).map(|l| l.name);
    let module = mode(form, pkg);
    let conflict = gap(form, text, module.as_deref(), owner);
    Component {
        sha256: digest(bytes),
        modules: None,
        roles: roles(path, text, lang.is_some() || module.is_some(), entry),
        language: lang,
        dialect: form.to_owned(),
        module,
        operations: status(lang, conflict.as_deref(), caps),
        context,
        conflict,
        targets: packages
            .get(path)
            .cloned()
            .or_else(|| build_targets(path, text)),
        bytes: bytes.clone(),
    }
}

pub(super) fn describe(files: &Files, caps: &[Capability]) -> BTreeMap<String, Component> {
    let packages = files
        .iter()
        .filter(|(p, _)| {
            Path::new(p)
                .file_name()
                .is_some_and(|n| n == "package.json")
        })
        .map(|(p, data)| (p.as_str(), package(data)))
        .collect();
    files
        .keys()
        .map(|p| (p.clone(), describe_one(p, files, &packages, caps)))
        .collect()
}
