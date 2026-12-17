// Disposable consumer. The Python adapter selects observations and identifies candidates.
use serde_json::{json, Value as V};
use std::io;

fn position(span: &V) -> V {
    json!([span["file"], span["line"], span["column"], span["end_line"], span["end_column"]])
}

fn join(input: &V, sample: &V) -> V {
    let events = sample["events"].as_array().expect("positions");
    assert_eq!(events.len(), 4, "incomplete history");
    let mut calls = vec![];
    let mut mismatch = false;
    let mut history = vec![sample["data"].clone(), sample["start"].clone()];
    for (event, role) in events.iter().zip(["stream", "loads", "import", "dispatch"]) {
        let edges = input["discovery"].as_array().unwrap().iter()
            .flat_map(|d| d["calls"]["outgoing"].as_array().unwrap())
            .filter(|edge| position(&edge["call"]) == event[0]).collect::<Vec<_>>();
        let [edge] = edges.as_slice() else { panic!("use span") };
        let observed = &event[1];
        let name = edge["call"]["spelling"].as_str().unwrap();
        let target = &edge["target"];
        match role {
            "stream" => {
                assert!(matches!(name, "f.read" | "f.getvalue"), "order");
                assert_eq!(observed, &json!(["BytesIO", &name[2..]]));
            }
            "loads" => {
                assert_eq!(name, "self.loads", "order");
                let seed = &input["discovery"][1]["seed"];
                assert_eq!(observed, &json!([seed["file"], seed["line"]]));
            }
            "import" => {
                assert_eq!(edge["resolver"], "resolved", "direct binding");
                assert_eq!(target["spelling"], "want_bytes");
                mismatch = *observed != json!([target["file"], target["line"]]);
                assert!(input["names"]["want_bytes"].as_array().unwrap().contains(observed));
            }
            _ => {
                assert_eq!(name, "signer.unsign");
                assert_eq!(edge["resolver"], "unresolved");
                assert!(input["names"]["unsign"].as_array().unwrap().contains(observed));
            }
        }
        let cursor = event[2].as_u64().expect("missing state");
        calls.push(json!({"edge":edge,"observed":observed,"cursor":cursor}));
        history.push(json!(cursor));
    }
    assert_eq!(sample["start"], 0);
    assert!(sample["start"].is_u64() && sample["cursor"].is_u64());
    assert!(sample["data"].is_string() && sample["result"].is_array());
    history.extend([sample["result"].clone(), sample["cursor"].clone()]);
    json!({"calls":calls,"history":history,"binding_conflict":mismatch,
           "dispatch":{"use":events[3][0],"observed":events[3][1],
           "alternatives":input["names"]["unsign"],"affects":["signer selection","return or error"]},
           "complete":false})
}

fn main() {
    let input: V = serde_json::from_reader(io::stdin()).unwrap();
    let discovery = input["discovery"].as_array().unwrap();
    assert_eq!(discovery.len(), 2);
    assert_eq!(discovery[0]["snapshot"], discovery[1]["snapshot"], "stale snapshot");
    assert_eq!(discovery[0]["snapshot"], input["snapshot"]);
    assert_eq!(input["attempt"], input["trace"]["attempt"], "stale attempt");
    let cases = input["trace"]["cases"].as_array().expect("missing runtime");
    assert!(!cases.is_empty());
    let mut output = vec![];
    for (i, sample) in cases.iter().enumerate() {
        let mut row = join(&input, sample);
        let reference = &input["reference"][i];
        row["decision"] = if reference.is_null() {
            json!("reference only")
        } else if reference["history"] != row["history"] {
            json!("refuse difference")
        } else if row["binding_conflict"] == true {
            json!("binding conflict")
        } else {
            json!("open dispatch")
        };
        output.push(row);
    }
    println!("{}", json!({"attempt":input["attempt"],"rows":output}));
}
