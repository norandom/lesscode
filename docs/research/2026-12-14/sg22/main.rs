use lesscode_core::stream_monitor::{verify_stream_preservation, StreamContract, StreamEvent};
use std::io::{self, BufRead};

fn main() {
    let contract = StreamContract {
        monitored_sinks: vec!["x".into(), "y".into(), "z".into()],
        commutative_sinks: ["z".into()].into_iter().collect(),
    };
    for line in io::stdin().lock().lines() {
        let [base, candidate]: [Vec<StreamEvent>; 2] =
            serde_json::from_str(&line.unwrap()).unwrap();
        let findings = verify_stream_preservation(&base, &candidate, &contract);
        println!("{}", serde_json::to_string(&findings).unwrap());
    }
}
