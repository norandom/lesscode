//! The vocabulary of the report: the terms of `.kiro/vocabulary.toml`, inside the binary.
//!
//! Governed by `.kiro/specs/report-set/design.md` (`dashboard::vocabulary`, decisions D10, D11 and
//! D14). The file is the owner's and is written in openidea-kiro's format, schema version 2. This
//! module applies the rules of that format that lesscode relies on; `kiro-cli vocab validate` is
//! the full validator. Every label the set page prints is the label of a term read here.

use std::collections::{BTreeMap, BTreeSet};
use std::fmt;
use std::sync::OnceLock;

use toml_edit::{DocumentMut, Item, Table};

/// Where the vocabulary lives, relative to the repository.
pub const FILE: &str = ".kiro/vocabulary.toml";
/// The vocabulary as it was when the binary was built.
pub const TEXT: &str = include_str!("../../../.kiro/vocabulary.toml");

const KINDS: [&str; 4] = ["entity", "bool", "enum", "int"];
const TERM_KEYS: [&str; 11] = [
    "topic",
    "label",
    "kind",
    "definition",
    "broader",
    "alt_labels",
    "values",
    "min",
    "max",
    "deprecated",
    "replaced_by",
];

/// One term, as a report set carries it.
#[derive(Debug, Clone, PartialEq, Eq, serde::Serialize, serde::Deserialize)]
#[serde(deny_unknown_fields)]
pub struct Term {
    pub topic: String,
    pub label: String,
    pub kind: String,
    pub definition: String,
    pub broader: Vec<String>,
    pub values: Vec<String>,
}

/// Why a vocabulary is not read: the place in the file and what is wrong there.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Invalid {
    pub at: String,
    pub why: String,
}

impl fmt::Display for Invalid {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{FILE}: {}: {}", self.at, self.why)
    }
}

fn invalid<T>(at: impl Into<String>, why: impl Into<String>) -> Result<T, Invalid> {
    Err(Invalid {
        at: at.into(),
        why: why.into(),
    })
}

/// The terms by id, and every label and alternative label, normalised, with the term it names.
#[derive(Debug)]
pub struct Vocabulary {
    terms: BTreeMap<String, Term>,
    by_word: BTreeMap<String, String>,
}

/// A label as the format compares it: trimmed, inner whitespace collapsed, in lower case.
pub fn normal(word: &str) -> String {
    word.split_whitespace()
        .collect::<Vec<_>>()
        .join(" ")
        .to_lowercase()
}

/// An id by the format's grammar: lower-case letters, digits and hyphens, 1 to 64 characters,
/// starting with a letter and ending with a letter or a digit.
fn is_id(id: &str) -> bool {
    let allowed = |c: char| c.is_ascii_lowercase() || c.is_ascii_digit() || c == '-';
    let first = id.chars().next().is_some_and(|c| c.is_ascii_lowercase());
    let last = id
        .chars()
        .last()
        .is_some_and(|c| c.is_ascii_lowercase() || c.is_ascii_digit());
    (1..=64).contains(&id.len()) && first && last && id.chars().all(allowed)
}

fn text(t: &Table, key: &str) -> String {
    t.get(key)
        .and_then(Item::as_str)
        .unwrap_or_default()
        .trim()
        .to_string()
}

fn words(t: &Table, at: &str, key: &str) -> Result<Vec<String>, Invalid> {
    let Some(item) = t.get(key) else {
        return Ok(Vec::new());
    };
    let Some(list) = item.as_array() else {
        return invalid(at, format!("{key} is not a list"));
    };
    list.iter()
        .map(|v| v.as_str().map(String::from).ok_or(()))
        .collect::<Result<Vec<_>, _>>()
        .or_else(|()| invalid(at, format!("{key} holds something that is not text")))
}

/// One term from its table, with the rules that concern it alone.
fn term(id: &str, t: &Table, topics: &BTreeSet<String>) -> Result<Term, Invalid> {
    let at = format!("terms.{id}");
    if !is_id(id) {
        return invalid(at, "the id does not follow the format's grammar");
    }
    if let Some((key, _)) = t.iter().find(|(key, _)| !TERM_KEYS.contains(key)) {
        return invalid(at, format!("{key} is not a field of a term"));
    }
    let (topic, label, definition) = (text(t, "topic"), text(t, "label"), text(t, "definition"));
    if topic.is_empty() || label.is_empty() || definition.is_empty() {
        return invalid(at, "a term needs its topic, its label and its definition");
    }
    if !topics.contains(&topic) {
        return invalid(
            at,
            format!("its topic {topic} is not declared under [topics]"),
        );
    }
    let kind = match text(t, "kind") {
        k if k.is_empty() => "entity".to_string(),
        k if KINDS.contains(&k.as_str()) => k,
        k => return invalid(at, format!("{k} is not a kind of the format")),
    };
    let values = words(t, &at, "values")?;
    if kind == "enum" && values.is_empty() {
        return invalid(at, "an enum needs its values");
    }
    let bound = |key: &str| t.get(key).and_then(Item::as_integer);
    if let (Some(min), Some(max)) = (bound("min"), bound("max")) {
        if min > max {
            return invalid(at, "min is above max");
        }
    }
    let broader = words(t, &at, "broader")?;
    Ok(Term {
        topic,
        label,
        kind,
        definition,
        broader,
        values,
    })
}

/// Every broader term exists, is of the same topic, and no term is its own ancestor.
fn check_broader(terms: &BTreeMap<String, Term>) -> Result<(), Invalid> {
    for (id, t) in terms {
        for parent in &t.broader {
            match terms.get(parent) {
                Some(p) if p.topic == t.topic => {}
                Some(_) => {
                    return invalid(
                        format!("terms.{id}"),
                        format!("its broader term {parent} is of another topic"),
                    )
                }
                None => {
                    return invalid(
                        format!("terms.{id}"),
                        format!("its broader term {parent} is not a term"),
                    )
                }
            }
        }
        let mut seen = BTreeSet::new();
        let mut open: Vec<&String> = t.broader.iter().collect();
        while let Some(parent) = open.pop() {
            if parent == id {
                return invalid(format!("terms.{id}"), "it is its own broader term");
            }
            if seen.insert(parent) {
                open.extend(terms[parent].broader.iter());
            }
        }
    }
    Ok(())
}

/// Reads a vocabulary and applies the format's rules lesscode relies on.
pub fn parse(source: &str) -> Result<Vocabulary, Invalid> {
    let doc: DocumentMut = source
        .parse()
        .or_else(|e| invalid("the file", format!("not TOML: {e}")))?;
    if doc.get("schema_version").and_then(Item::as_str) != Some("2") {
        return invalid(
            "schema_version",
            "a vocabulary of schema version \"2\" is read",
        );
    }
    let topics: BTreeSet<String> = doc
        .get("topics")
        .and_then(Item::as_table)
        .map_or_else(BTreeSet::new, |t| {
            t.iter().map(|(k, _)| k.to_string()).collect()
        });
    if let Some(bad) = topics.iter().find(|t| !is_id(t)) {
        return invalid(
            format!("topics.{bad}"),
            "the id does not follow the format's grammar",
        );
    }
    let Some(table) = doc.get("terms").and_then(Item::as_table) else {
        return invalid("terms", "the vocabulary has no [terms] table");
    };
    let mut v = Vocabulary {
        terms: BTreeMap::new(),
        by_word: BTreeMap::new(),
    };
    for (id, item) in table.iter() {
        let Some(t) = item.as_table() else {
            return invalid(format!("terms.{id}"), "a term is a table");
        };
        let term = term(id, t, &topics)?;
        for word in std::iter::once(term.label.clone()).chain(words(t, id, "alt_labels")?) {
            if let Some(other) = v.by_word.insert(normal(&word), id.to_string()) {
                if other != id {
                    return invalid(
                        format!("terms.{id}"),
                        format!("{word:?} also names the term {other}"),
                    );
                }
            }
        }
        v.terms.insert(id.to_string(), term);
    }
    check_broader(&v.terms)?;
    Ok(v)
}

/// The vocabulary inside the binary, read once.
pub fn bundled() -> Result<&'static Vocabulary, Invalid> {
    static READ: OnceLock<Result<Vocabulary, Invalid>> = OnceLock::new();
    READ.get_or_init(|| parse(TEXT))
        .as_ref()
        .map_err(Clone::clone)
}

/// The hash of the vocabulary inside the binary, taken over its text with LF line ends, so that a
/// checkout with CRLF line ends gives the same hash and the same set.
pub fn sha256() -> String {
    crate::receipt::sha256_hex(TEXT.replace("\r\n", "\n").as_bytes())
}

/// The topic whose terms every report set carries.
pub const REPORT_TOPIC: &str = "refactoring-report";

impl Vocabulary {
    pub fn terms(&self) -> &BTreeMap<String, Term> {
        &self.terms
    }

    pub fn term(&self, id: &str) -> Option<&Term> {
        self.terms.get(id)
    }

    /// The term a label or an alternative label names.
    pub fn named(&self, word: &str) -> Option<&str> {
        self.by_word.get(&normal(word)).map(String::as_str)
    }

    /// The terms a report set carries: every term of the report's topic, and the terms named.
    pub fn carried(&self, used: &BTreeSet<String>) -> BTreeMap<String, Term> {
        let kept = |(id, t): &(&String, &Term)| t.topic == REPORT_TOPIC || used.contains(*id);
        let terms = self.terms.iter().filter(kept);
        terms.map(|(id, t)| (id.clone(), t.clone())).collect()
    }

    /// Whether `parent` is a broader term of `id`.
    pub fn under(&self, id: &str, parent: &str) -> bool {
        self.terms
            .get(id)
            .is_some_and(|t| t.broader.iter().any(|b| b == parent))
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    const HEAD: &str = "schema_version = \"2\"\n[topics.t]\nlabel = \"T\"\n";

    fn with(terms: &str) -> Result<Vocabulary, Invalid> {
        parse(&format!("{HEAD}{terms}"))
    }

    fn why(terms: &str) -> String {
        with(terms).unwrap_err().why
    }

    #[test]
    fn the_bundled_vocabulary_is_read() {
        let v = bundled().unwrap();
        assert!(v.terms().len() >= 50);
        assert_eq!(v.named("  Lens "), Some("dimension"));
        assert!(v.under("mutants-killed", "test-strength"));
        for (old, current, id) in [
            ("Tokens", "Syntax tree leaves", "token-count"),
            ("AST nodes", "Named syntax nodes", "ast-node-count"),
        ] {
            assert_eq!(v.named(old), Some(id));
            assert_eq!(v.named(current), Some(id));
            assert_eq!(v.term(id).unwrap().label, current);
            assert!(v.under(id, "size"));
        }
    }

    /// Requirement 10.8 and decision D14: no definition may be printed before it is checked
    /// against the code that computes the number. A term not yet checked is preceded by a
    /// comment line that says only "verify".
    #[test]
    fn every_definition_of_the_vocabulary_is_checked() {
        let marked: Vec<_> = TEXT
            .lines()
            .enumerate()
            .filter(|(_, l)| l.trim() == "# verify")
            .map(|(n, _)| n + 1)
            .collect();
        assert!(
            marked.is_empty(),
            "{FILE} still marks definitions as not checked at lines {marked:?}"
        );
    }

    #[test]
    fn a_term_needs_its_topic_its_label_and_its_definition() {
        assert!(why("[terms.a]\ntopic = \"t\"\nlabel = \"A\"\n").contains("definition"));
        assert!(
            why("[terms.a]\ntopic = \"u\"\nlabel = \"A\"\ndefinition = \"d\"\n")
                .contains("not declared")
        );
    }

    #[test]
    fn ids_kinds_and_bounds_follow_the_format() {
        assert!(
            why("[terms.A-b]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\n")
                .contains("grammar")
        );
        assert!(
            why("[terms.a-]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\n")
                .contains("grammar")
        );
        assert!(why(
            "[terms.a]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\nkind = \"enum\"\n"
        )
        .contains("values"));
        assert!(why(
            "[terms.a]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\nkind = \"float\"\n"
        )
        .contains("kind"));
        assert!(why("[terms.a]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\nkind = \"int\"\nmin = 3\nmax = 1\n").contains("min"));
        assert!(
            why("[terms.a]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\nnote = \"x\"\n")
                .contains("not a field")
        );
    }

    #[test]
    fn a_label_names_one_term_only() {
        let two = "[terms.a]\ntopic = \"t\"\nlabel = \"A\"\ndefinition = \"d\"\n[terms.b]\ntopic = \"t\"\nlabel = \"B\"\ndefinition = \"d\"\nalt_labels = [\" a \"]\n";
        assert!(why(two).contains("also names the term a"));
    }

    #[test]
    fn broader_terms_exist_share_the_topic_and_form_no_cycle() {
        let t = |id: &str, topic: &str, broader: &str| {
            format!("[terms.{id}]\ntopic = \"{topic}\"\nlabel = \"{id}\"\ndefinition = \"d\"\nbroader = [{broader}]\n")
        };
        assert!(why(&t("a", "t", "\"z\"")).contains("not a term"));
        let other_topic = format!(
            "[topics.u]\nlabel = \"U\"\n{}{}",
            t("a", "t", "\"b\""),
            t("b", "u", "")
        );
        assert!(why(&other_topic).contains("another topic"));
        assert!(
            why(&format!("{}{}", t("a", "t", "\"b\""), t("b", "t", "\"a\"")))
                .contains("its own broader")
        );
    }

    #[test]
    fn the_schema_version_and_the_terms_table_are_required() {
        assert!(parse("[terms]\n")
            .unwrap_err()
            .at
            .contains("schema_version"));
        assert!(parse("schema_version = \"2\"\n")
            .unwrap_err()
            .why
            .contains("[terms]"));
        assert!(parse("schema_version = \"2\"\n[terms\n")
            .unwrap_err()
            .why
            .contains("not TOML"));
    }
}
