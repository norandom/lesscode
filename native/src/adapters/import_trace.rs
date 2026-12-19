//! Validate the reviewed observation against the plain invocation and both
//! actual loads. Only payload events participate in behavioral comparison.
use super::ordered::Import;
use crate::scope::discovery::inventory;
use serde_json::{json, Value};
use std::path::Path;
type R<T> = Result<T, String>;
use std::collections::BTreeMap;

pub(crate) struct Binding<'a> {
    pub paths: [&'a str; 4],
    pub test: &'a str,
    pub expected: &'a Value,
}
impl Binding<'_> {
    pub fn commands<'a>(&'a self, x: &'a Import) -> [(&'static str, [&'a str; 3]); 2] {
        [
            ("caller", [&x.node, "--check", self.paths[1]]),
            ("callee", [&x.node, "--test", self.test]),
        ]
    }
}
impl Import {
    pub const ROLES: [(&'static str, &'static str); 4] = [
        ("javascript", "source"),
        ("javascript", "launcher"),
        ("typescript", "source"),
        ("javascript", "emit"),
    ];

    pub const INTERFACE: &'static str = "node-esm-argv-v1";
    pub const TRANSFORMS: [&'static str; 2] = ["copy", "prebuilt-typescript"];
}

pub(crate) fn inspect(
    root: &Path,
    s: &Binding,
    x: &Import,
    side: &str,
    row: &mut Value,
) -> R<String> {
    let inv = inventory::read(root, None)?;
    let expected = &s.expected[side];
    for (i, p) in s.paths.iter().enumerate() {
        // The source launcher imports relative to its deployed location.
        // Preserve unresolved structural leads separately. The executable
        // edge below and both runtime loads must still agree.
        let file = inv
            .files
            .get(*p)
            .ok_or_else(|| format!("missing endpoint {}", p))?;
        let info = file.modules.as_ref().ok_or("missing endpoint metadata")?;
        row["structural"][*p] = json!(info.gaps);
        if file.language != Some(Import::ROLES[i].0)
            || file.module.as_deref() != Some("module")
            || file
                .conflict
                .as_ref()
                .is_some_and(|e| !info.gaps.contains(e))
            || (i == 0 && !info.copies.contains(&s.paths[1].to_owned()))
        {
            return Err(format!("conflicting endpoint {}", p));
        }
        if expected[i] != file.sha256 || file.sha256 != x.artifacts[usize::from(side == "step")][i]
        {
            return Err(format!("stale endpoint {}", p));
        }
    }
    let [_, launcher, _, handler] = s.paths;
    let modules = inv.files[launcher]
        .modules
        .as_ref()
        .ok_or("no launcher imports")?;
    if !matches!(modules.dependencies.as_slice(),[edge] if edge.request==x.request && edge.target.as_deref()==Some(handler))
    {
        return Err("missing or ambiguous launcher import".into());
    }
    Ok(inv.snapshot)
}

pub(crate) fn observe(
    root: &Path,
    s: &Binding,
    x: &Import,
    input: &[String],
    ticket: &str,
    command: impl Fn(&Path, &[&str], BTreeMap<String, String>) -> Value,
    read: impl FnOnce(&Path, &str) -> R<Vec<u8>>,
) -> R<Value> {
    let [_, caller, _, handler] = s.paths;
    let mut args = vec![x.node.as_str(), caller];
    args.extend(input.iter().map(String::as_str));
    let plain = command(root, &args, Default::default());
    let probe = format!("./{}", x.probe);
    args.splice(1..1, ["--import", &probe]);
    let dir = root.parent().ok_or("missing trace directory")?;
    let env = BTreeMap::from([
        ("LESSCODE_ATTEMPT".into(), ticket.into()),
        ("LESSCODE_HANDLER".into(), handler.into()),
        (
            "TRACE".into(),
            dir.join(ticket)
                .to_str()
                .ok_or("invalid trace path")?
                .to_owned(),
        ),
    ]);
    let traced = command(root, &args, env);
    let raw = read(dir, ticket)?;
    if raw.len() > 1024 * 1024 {
        return Err("oversized import observation".into());
    }
    let events = std::str::from_utf8(&raw)
        .map_err(|e| e.to_string())?
        .lines()
        .map(|line| serde_json::from_str::<Value>(line).map_err(|e| e.to_string()))
        .collect::<R<Vec<_>>>()?;
    Ok(json!({"plain":plain,"traced":traced,"events":events}))
}

fn result(row: &Value, cmd: Value, exit: i64) -> R<&str> {
    if row["command"] != cmd
        || row["exit"] != exit
        || row["timeout"] != false
        || row["error"] != Value::Null
    {
        return Err(format!("unverified process {cmd}"));
    }
    row["output"]
        .as_str()
        .ok_or_else(|| "missing command output".into())
}

fn output(reply: &Value, exit: &Value, plain: &str, traced: &str) -> bool {
    match reply[0].as_str() {
        Some("stdout") => {
            exit == &json!(["exit", 0]) && reply == &json!(["stdout", plain]) && plain == traced
        }
        Some("throw") => {
            let (Some(kind), Some(message)) = (reply[1].as_str(), reply[2].as_str()) else {
                return false;
            };
            let text = format!("{kind}: {message}");
            !kind.is_empty()
                && !message.is_empty()
                && exit == &json!(["exit", 1])
                && reply == &json!(["throw", kind, message])
                && [plain, traced]
                    .iter()
                    .all(|out| out.lines().any(|l| l == text))
        }
        _ => false,
    }
}

fn sequence<'a>(
    case: &'a Value,
    argv: &[String],
    ticket: &str,
    hashes: &[String; 4],
    commands: [Value; 2],
) -> R<[&'a Value; 5]> {
    let events = case["events"]
        .as_array()
        .ok_or("missing boundary observation")?;
    let [start, caller, load, receive, call, reply, exit] = events.as_slice() else {
        return Err("missing or repeated import event".into());
    };
    let status = exit[1].as_i64().ok_or("unknown exit")?;
    let [plain, traced] = commands;
    if start != &json!(["start", ticket, argv])
        || caller != &json!(["launcher", hashes[1]])
        || load != &json!(["load", hashes[3]])
        || receive[0] != "receive"
        || receive.as_array().is_none_or(|a| a.len() != 2)
        || receive[1]
            .as_array()
            .is_none_or(|a| a.iter().any(|v| !v.is_string()))
        || call[0] != "call"
        || call.as_array().is_none_or(|a| a.len() < 2)
        || !crate::adapters::ordered::exact(call)
        || !output(
            reply,
            exit,
            result(&case["plain"], plain, status)?,
            result(&case["traced"], traced, status)?,
        )
    {
        return Err("unbound, incomplete or divergent import observation".into());
    }
    Ok([&start[2], receive, call, reply, exit])
}

fn observations<'a>(
    s: &Binding,
    doc: &'a Value,
    x: &Import,
    side: &str,
    index: usize,
) -> R<Vec<[&'a Value; 5]>> {
    let row = &doc["boundary"][side];
    let ticket = format!(
        "{}-{side}-import",
        doc["run"].as_str().ok_or("missing run")?
    );
    let [_, launcher, _, _] = s.paths;
    for (name, cmd) in s.commands(x) {
        result(&row[name], json!(cmd), 0)?;
    }
    let cases = row["cases"].as_array().ok_or("unobserved import")?;
    if cases.len() != x.inputs.len()
        || row["ticket"] != ticket
        || row.get("gap").is_some()
        || row["snapshot"].as_str().is_none_or(|h| h.len() != 64)
        || s.expected[side] != json!(x.artifacts[index])
    {
        return Err("stale or incomplete endpoint pair".into());
    }
    cases
        .iter()
        .zip(&x.inputs)
        .enumerate()
        .map(|(i, (case, args))| {
            let probe = format!("./{}", x.probe);
            let commands = [
                vec![x.node.as_str(), launcher],
                vec![x.node.as_str(), "--import", &probe, launcher],
            ]
            .map(|mut v| {
                v.extend(args.iter().map(String::as_str));
                json!(v)
            });
            sequence(
                case,
                args,
                &format!("{ticket}-{i}"),
                &x.artifacts[index],
                commands,
            )
        })
        .collect()
}

pub(crate) fn compare(s: &Binding, doc: &Value, x: &Import) -> R<Vec<(usize, usize)>> {
    let before = observations(s, doc, x, "base", 0)?;
    let after = observations(s, doc, x, "step", 1)?;
    Ok(before
        .iter()
        .zip(after)
        .enumerate()
        .filter_map(|(i, (a, b))| {
            a.iter()
                .zip(&b)
                .position(|(x, y)| x != y)
                .map(|pos| (i, pos))
        })
        .collect())
}

#[cfg(test)]
mod tests {
    use super::*;
    fn sample() -> Value {
        let run = json!({"command":["test"],"exit":0,"timeout":false,"error":null,"output":"same"});
        json!({"plain":run,"traced":run,"events":[
            ["start","run-1",["intent"]],["launcher","copy"],["load","emit"],
            ["receive",["intent"]],["call","value",[]],["stdout","same"],["exit",0]
        ]})
    }
    fn check(row: &Value) -> R<[&Value; 5]> {
        sequence(
            row,
            &["intent".into()],
            "run-1",
            &["src".into(), "copy".into(), "ts".into(), "emit".into()],
            [json!(["test"]), json!(["test"])],
        )
    }
    #[test]
    fn both_loads_and_every_ordered_event_are_required() {
        assert!(check(&sample()).is_ok());
        for i in 0..7 {
            let mut row = sample();
            row["events"].as_array_mut().unwrap().remove(i);
            assert!(check(&row).is_err());
            if i > 0 {
                let mut row = sample();
                row["events"].as_array_mut().unwrap().swap(i - 1, i);
                assert!(check(&row).is_err());
            }
        }
        for i in 0..3 {
            let mut row = sample();
            row["events"][i][1] = json!("substitution");
            assert!(check(&row).is_err());
        }
    }

    #[test]
    fn equal_responses_do_not_hide_changed_requests_or_calls() {
        let base = sample();
        for index in [3, 4] {
            let mut step = sample();
            step["events"][index][1] = json!(["changed"]);
            assert_ne!(check(&base).unwrap(), check(&step).unwrap());
        }
        let mut step = sample();
        step["plain"]["output"] = json!("other");
        assert!(check(&step).is_err());
    }

    #[test]
    fn exceptions_must_match_plain_and_observed_commands() {
        let reply = json!(["throw", "TypeError", "bad value"]);
        let exit = json!(["exit", 1]);
        let text = "stack\nTypeError: bad value\n";
        assert!(output(&reply, &exit, text, text));
        assert!(!output(&reply, &exit, text, "different"));
        assert!(!output(&reply, &json!(["exit", 0]), text, text));
    }
}
