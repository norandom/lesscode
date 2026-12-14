"""Install one source variant at a time in the disposable SG20 copy."""
from pathlib import Path
import subprocess
import sys

source = Path("src/tools/guide-optimizer/src/adapter.rs")
original = Path("original.rs").read_text()


def once(text, key, value):
    assert text.count(key) == 1, key
    return text.replace(key, value)


old = "judged = Some(verdict);"
new = "judged.get_or_insert(verdict);"
mutant = once(original, old, new)


def instrument():
    # Keep one() unchanged. Add an observed twin in mod trials for training calls.
    start = original.index("    fn one(")
    end = original.index("    /// Fresh authoring calls", start)
    method = once(original[start:end], "fn one(&self,", "fn training(&self, checks: &mut Vec<Value>,")
    method = once(method, old, """
            let inspect = |v: &Verdict| json!({
                "score": v.score, "admitted": v.admitted, "same": v.same,
                "feedback": v.feedback, "behaviour": v.behaviour
            });
            let current = inspect(&verdict);
            judged.get_or_insert(verdict);
            checks.push(json!({"computed": current, "stored": inspect(judged.as_ref().unwrap())}));""")
    harness = Path("harness.rs").read_text()
    start = harness.index("    fn through_the_adapter(")
    end = harness.index("    /// The loop with", start)
    run = once(harness[start:end], "through_the_adapter(case:", "through_training(checks: &mut Vec<Value>, case:")
    run = once(run, "authoring.one(", "authoring.training(checks, ")
    run = once(run, "authoring.repairs = REPAIRS;",
               'authoring.repairs = case["replies"].as_array().unwrap().len() - 1;')
    probe = Path("adapter_probe.rs").read_text()
    probe = once(probe, "let events:", """let training = word.starts_with('T');
                let word = word.strip_prefix('T').unwrap_or(word);
                let events:""")
    probe = once(probe, 'let record = through_the_adapter(&json!({"replies": events}));', """
                let case = json!({"replies": events});
                let record = if training {
                    let mut checks = vec![];
                    let value = through_training(&mut checks, &case);
                    json!({"record": value.to_string(), "checks": checks})
                } else {
                    through_the_adapter(&case)
                };""")
    return "    impl Authoring {\n" + method + "    }\n" + run + probe


mode = sys.argv[1]
assert mode in ("suite", "observed", "mutant", "clean")
source.write_text(mutant if mode in ("suite", "mutant") else original)
if mode != "suite":
    # The offline builds have the scripted fixture only. No observation or socket.
    extra = Path("extra.rs")
    extra.write_text(instrument() if mode == "observed" else "")
    subprocess.run([sys.executable, "prepare.py", "src", "harness.rs", str(extra)], check=True)
