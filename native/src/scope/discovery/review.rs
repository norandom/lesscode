//! Separate observed writes from possible field users and tests.
use super::{
    edges::Neighborhood,
    index::{site, Index, Site},
    Inventory, ScopeError, LIMIT, SCHEMA,
};
use crate::adapters::driver::tree::walk;
use serde::Serialize;
use std::collections::BTreeSet;

#[derive(Default, Serialize)]
pub struct Leads {
    pub assignments: BTreeSet<Site>,
    pub field_mentions: BTreeSet<Site>,
    pub other_receivers: BTreeSet<Site>,
    pub indirect_tests: BTreeSet<Site>,
}

#[derive(Serialize)]
pub struct Review {
    pub receipt: &'static str,
    pub snapshot: String,
    pub inventory: Inventory,
    pub visited: usize,
    pub file_limit: usize,
    pub direct_hops: usize,
    pub seed: Site,
    pub calls: Neighborhood,
    pub exports: Vec<Site>,
    pub leads: Leads,
    pub review_required: bool,
    pub complete: bool,
    pub limitations: [&'static str; 4],
}

impl Inventory {
    pub fn discover(
        self,
        file: &str,
        function: &str,
        line: Option<usize>,
        expected: Option<&str>,
    ) -> Result<Review, ScopeError> {
        let snapshot = self.identity(expected)?;
        let index = Index::build(&self)?;
        let seed = index.seed(file, function, line)?.clone();
        let mut calls = self.neighborhood(&index, &seed);
        let exports = self.explain(&index, &seed, &mut calls);
        let leads = self.leads(&index, &calls);
        Ok(Review {
            receipt: SCHEMA,
            snapshot,
            visited: self.files.len(),
            inventory: self,
            file_limit: LIMIT,
            direct_hops: 1,
            seed,
            calls,
            exports,
            leads,
            review_required: true,
            complete: false,
            limitations: [
                "One direct hop. Indirect tests are name matches, not coverage.",
                "Import suggestions are static and may miss rebinding or dynamic dispatch.",
                "Matching field names do not establish receiver identity or execution order.",
                "External calls and unobserved files require review.",
            ],
        })
    }

    fn leads(&self, index: &Index, calls: &Neighborhood) -> Leads {
        let mut result = Leads::default();
        let mut callers = BTreeSet::new();
        let mut sites = BTreeSet::new();
        for edge in &calls.incoming {
            callers.insert(edge.call.owner.rsplit('.').next().unwrap_or_default());
            sites.insert((edge.call.file.as_str(), edge.call.offset));
        }
        for call in &index.calls {
            if self.files[&call.file].role == "test"
                && callers.contains(call.spelling.rsplit('.').next().unwrap_or_default())
                && !calls.direct_tests.iter().any(|e| e.call == *call)
            {
                result.indirect_tests.insert(call.clone());
            }
        }
        let mut fields = BTreeSet::new();
        for (path, tree) in &index.trees {
            for node in walk(&tree.root())
                .iter()
                .filter(|n| n.kind() == "assignment")
            {
                if let (Some(left), Some(right)) = (node.field("left"), node.field("right")) {
                    if right.kind() == "call"
                        && sites.contains(&(path.as_str(), right.range().start))
                    {
                        result.assignments.insert(site(path, &left, &left.text()));
                        if left.kind() == "attribute" {
                            fields.insert(left.text().into_owned());
                        }
                    }
                }
            }
        }
        if fields.is_empty() {
            return result;
        }
        let suffixes: BTreeSet<_> = fields.iter().filter_map(|s| s.rsplit('.').next()).collect();
        for (path, tree) in &index.trees {
            for n in walk(&tree.root())
                .iter()
                .filter(|n| n.kind() == "attribute")
            {
                let text = n.text();
                if !suffixes.contains(text.rsplit('.').next().unwrap_or_default()) {
                    continue;
                }
                let loc = site(path, n, &text);
                if result.assignments.contains(&loc) {
                    continue;
                }
                if fields.contains(text.as_ref()) {
                    result.field_mentions.insert(loc);
                } else {
                    result.other_receivers.insert(loc);
                }
            }
        }
        result
    }
}
