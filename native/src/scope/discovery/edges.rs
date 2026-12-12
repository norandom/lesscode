//! A one-hop view over the existing conservative call-layer result.
use super::{
    index::{Index, Site},
    Inventory,
};
use crate::{
    metrics::{measure_call_layers, CallSource},
    model::Language,
    scope::SourceSpan,
};
use serde::Serialize;
use std::collections::BTreeMap;

#[derive(Debug, Serialize)]
pub struct Edge {
    pub call: Site,
    pub target: Option<Site>,
    pub resolver: String,
    pub evidence: Vec<Site>,
}

#[derive(Default, Serialize)]
pub struct Neighborhood {
    pub incoming: Vec<Edge>,
    pub outgoing: Vec<Edge>,
    pub direct_tests: Vec<Edge>,
    pub alternatives: Vec<Edge>,
}

impl Inventory {
    fn targets(&self, index: &Index) -> BTreeMap<(String, usize), (&'static str, Option<Site>)> {
        let mut sources = Vec::new();
        let mut spans = Vec::new();
        let mut physical = BTreeMap::new();
        for (path, file) in &self.files {
            let module = file.module_path.as_str();
            physical.insert(module, path);
            sources.push(CallSource {
                path: module,
                source: file.text.as_bytes(),
                language: Language::Python,
            });
            spans.push(SourceSpan {
                path: module.into(),
                start: 0,
                end: file.text.len(),
            });
        }
        let layers = measure_call_layers(&sources, &spans, &spans, "discovery", Language::Python);
        let defs: BTreeMap<_, _> = index
            .definitions
            .iter()
            .map(|d| {
                (
                    format!("{}:{}", self.files[&d.file].module_path, d.offset),
                    d,
                )
            })
            .collect();
        let mut results = BTreeMap::new();
        for edge in layers.resolved {
            let target = defs.get(&edge.target).map(|d| (*d).clone());
            results.insert(
                (
                    physical[edge.location.path.as_str()].clone(),
                    edge.location.start,
                ),
                ("resolved", target),
            );
        }
        for id in layers.unresolved.0.keys() {
            if let Some((module, start)) = id.rsplit_once(':') {
                if let (Some(path), Ok(at)) = (physical.get(module), start.parse()) {
                    results.insert(((*path).clone(), at), ("unresolved", None));
                }
            }
        }
        results
    }

    pub fn neighborhood(&self, index: &Index, seed: &Site) -> Neighborhood {
        let mut bindings = self.targets(index);
        let mut result = Neighborhood::default();
        for call in &index.calls {
            let (resolver, target) = bindings
                .remove(&(call.file.clone(), call.offset))
                .unwrap_or(("unclassified", None));
            let outgoing = call.file == seed.file && call.owner_line == Some(seed.line);
            let same = call.spelling.rsplit('.').next() == Some(seed.spelling.as_str());
            let incoming = target.as_ref() == Some(seed);
            if !outgoing && !same && !incoming {
                continue;
            }
            let edge = Edge {
                call: call.clone(),
                target,
                resolver: resolver.into(),
                evidence: Vec::new(),
            };
            if outgoing {
                result.outgoing.push(edge);
            } else if incoming {
                if self.files[&call.file].role == "test" {
                    result.direct_tests.push(edge);
                } else {
                    result.incoming.push(edge);
                }
            } else {
                result.alternatives.push(edge);
            }
        }
        result
    }
}
