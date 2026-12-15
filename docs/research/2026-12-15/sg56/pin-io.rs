
#[test]
fn the_observer_is_quiet_and_reports_the_answered_script() {
    use std::io::Write;
    use std::process::{Command, Stdio};
    let mut child = Command::new(env!("CARGO_BIN_EXE_lesscode-model"))
        .stdin(Stdio::piped())
        .stdout(Stdio::piped())
        .stderr(Stdio::piped())
        .spawn()
        .unwrap();
    child.stdin.take().unwrap().write_all(b"[1,0]\n").unwrap();
    let result = child.wait_with_output().unwrap();
    assert!(result.status.success());
    assert!(result.stderr.is_empty());
    let row: Value = serde_json::from_slice(&result.stdout).unwrap();
    assert_eq!(row[0][0]["user"], "task a");
    assert_eq!(row[1], serde_json::json!([["a", "good"]]));
    assert_eq!(row[3][0], "GoodEnoughDirect");
}
