//! Keep every competing declaration and traverse both directions without executing a project.
use super::leads::Leads;
use serde::Serialize;
use std::collections::{BTreeMap, BTreeSet, VecDeque};

pub type Index = BTreeMap<String, Leads>;
type Id = (String, Option<usize>);
const MAX_EDGES: usize = 8192;

#[derive(Serialize)]
pub struct Reference {
    pub file: String,
    pub call: usize,
    pub targets: Vec<Id>,
}

#[derive(Default, Serialize)]
pub struct Graph {
    pub declarations: BTreeMap<String, Vec<Id>>,
    pub references: Vec<Reference>,
    pub order: Vec<Id>,
    pub direct_tests: BTreeSet<String>,
    pub indirect_tests: BTreeSet<String>,
    pub unresolved: Vec<(String, usize)>,
    pub truncated: bool,
}

pub fn seed(index: &Index, path: &str, name: &str, line: Option<usize>) -> Result<Id, String> {
    let file = index
        .get(path)
        .ok_or_else(|| format!("{path}: unavailable or outside selected roots"))?;
    let candidates: Vec<_> = file
        .functions
        .iter()
        .enumerate()
        .filter(|(_, f)| f.name == name && line.is_none_or(|n| n == f.start_line))
        .collect();
    match candidates.as_slice() {
        [(id, _)] => Ok((path.to_owned(), Some(*id))),
        [] => Err(format!(
            "{path}: no declaration of {name} at the selected location"
        )),
        _ => Err(format!(
            "{path}: ambiguous {name}, select --line from {candidates:?}"
        )),
    }
}

impl Graph {
    fn connect(&mut self, index: &Index) -> BTreeMap<Id, BTreeSet<Id>> {
        let mut neighbors = BTreeMap::<Id, BTreeSet<Id>>::new();
        for (file, leads) in index {
            for (i, f) in leads
                .functions
                .iter()
                .enumerate()
                .filter(|(_, f)| !f.anonymous)
            {
                self.declarations
                    .entry(f.name.clone())
                    .or_default()
                    .push((file.clone(), Some(i)));
            }
        }
        let mut remaining = MAX_EDGES;
        for (file, leads) in index {
            for (call, site) in leads.calls.iter().enumerate() {
                let from = (file.clone(), site.caller);
                let choices = site
                    .name
                    .as_ref()
                    .and_then(|n| self.declarations.get(n))
                    .map(Vec::as_slice)
                    .unwrap_or_default();
                if choices.len() != 1 {
                    self.unresolved.push((file.clone(), call));
                }
                if choices.len().max(1) > remaining {
                    self.truncated = true;
                    return neighbors;
                }
                remaining -= choices.len().max(1);
                for to in choices {
                    neighbors
                        .entry(from.clone())
                        .or_default()
                        .insert(to.clone());
                    neighbors
                        .entry(to.clone())
                        .or_default()
                        .insert(from.clone());
                }
                self.references.push(Reference {
                    file: file.clone(),
                    call,
                    targets: choices.to_vec(),
                });
            }
        }
        neighbors
    }

    pub fn explore(index: &Index, seed: Id, tests: &BTreeSet<String>) -> Self {
        let mut result = Self::default();
        let neighbors = result.connect(index);
        let mut visited = BTreeSet::from([seed.clone()]);
        let mut next = VecDeque::from([(seed, 0)]);
        while let Some((id, distance)) = next.pop_front() {
            if distance > 0 && tests.contains(&id.0) {
                if distance <= 1 {
                    result.direct_tests.insert(id.0.clone());
                } else {
                    result.indirect_tests.insert(id.0.clone());
                }
            }
            for other in neighbors.get(&id).into_iter().flatten() {
                if visited.insert(other.clone()) {
                    next.push_back((other.clone(), distance + 1));
                }
            }
            result.order.push(id);
        }
        result
            .indirect_tests
            .retain(|p| !result.direct_tests.contains(p));
        result
    }
}
