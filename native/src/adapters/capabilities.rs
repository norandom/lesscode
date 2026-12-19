//! Structural admission and CLI spellings. Runtime support is a separate claim.
use super::driver::{registry::embedded, tree::grammar};
use serde::Serialize;

#[derive(Serialize)]
pub struct Language {
    pub name: &'static str,
    pub aliases: &'static [&'static str],
    pub forms: &'static [&'static str],
    pub parser: &'static str,
}

const LANGUAGES: &[Language] = &[
    Language {
        name: "javascript",
        aliases: &["js"],
        forms: &["js", "mjs", "cjs", "jsx", "node-entry"],
        parser: "tree-sitter-javascript@0.25.0",
    },
    Language {
        name: "rust",
        aliases: &["rs"],
        forms: &["rs"],
        parser: "tree-sitter-rust@0.24.2",
    },
    Language {
        name: "java",
        aliases: &[],
        forms: &["java"],
        parser: "tree-sitter-java@0.23.5",
    },
    Language {
        name: "typescript",
        aliases: &["ts"],
        forms: &["ts", "tsx", "mts", "cts"],
        parser: "tree-sitter-typescript@0.23.2",
    },
    Language {
        name: "python",
        aliases: &["py"],
        forms: &["py", "pyi"],
        parser: "tree-sitter-python@0.25.0",
    },
];

pub fn normalize_lang(lang: &str) -> Result<&'static str, String> {
    let name = lang.to_lowercase();
    LANGUAGES
        .iter()
        .find(|l| l.name == name || l.aliases.contains(&name.as_str()))
        .map(|l| l.name)
        .ok_or_else(|| {
            let names = LANGUAGES
                .iter()
                .map(|l| l.name)
                .collect::<Vec<_>>()
                .join(", ");
            format!("Unsupported language '{lang}'. Supported: {names}")
        })
}

pub fn language(form: &str) -> Option<&'static Language> {
    LANGUAGES.iter().find(|l| l.forms.contains(&form))
}

#[derive(Serialize)]
pub struct Capability {
    #[serde(flatten)]
    pub language: &'static Language,
    pub pack_sha256: Option<String>,
    pub unavailable: Option<String>,
}

pub fn registry() -> Vec<Capability> {
    LANGUAGES
        .iter()
        .map(|language| {
            let pack = embedded(language.name)
                .map_err(|e| e.to_string())
                .and_then(|p| grammar(language.name).map(|_| p.digest.clone()));
            let (pack_sha256, unavailable) = match pack {
                Ok(hash) => (Some(hash), None),
                Err(reason) => (None, Some(reason)),
            };
            Capability {
                language,
                pack_sha256,
                unavailable,
            }
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn registry_matches_the_binary_and_its_locks() {
        let packs = crate::adapters::driver::registry::shipped().unwrap();
        assert_eq!(packs.len(), LANGUAGES.len());
        let lock = toml_edit::Document::parse(include_str!("../../Cargo.lock")).unwrap();
        let packages = lock["package"].as_array_of_tables().unwrap();
        for entry in registry() {
            assert!(entry.unavailable.is_none());
            let lang = entry.language;
            let (name, version) = lang.parser.split_once('@').unwrap();
            assert!(
                packages.iter().any(|package| {
                    package["name"].as_str() == Some(name)
                        && package["version"].as_str() == Some(version)
                }),
                "missing locked parser {name}@{version}"
            );
            for alias in lang.aliases {
                assert_eq!(normalize_lang(alias).unwrap(), lang.name);
            }
        }
    }
}
