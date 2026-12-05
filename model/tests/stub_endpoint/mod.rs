//! A local stub service for the seam's tests: it answers from a script and
//! keeps what it was sent, so a test can look at the request as it was on
//! the wire. No test of this crate calls a real endpoint.
#![allow(dead_code)]

pub mod built_in;

use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::atomic::{AtomicUsize, Ordering};
use std::sync::{Arc, Mutex};
use std::time::Duration;

/// One scripted answer: status, extra header lines (each ending in `\r\n`),
/// body. The last entry of a script repeats.
pub type Answer = (u16, &'static str, String);

/// What the stub received: the request line and the body.
#[derive(Clone, Debug)]
pub struct Seen {
    pub line: String,
    pub head: String,
    pub body: String,
}

impl Seen {
    pub fn json(&self) -> serde_json::Value {
        serde_json::from_str(&self.body).expect("the request body is JSON")
    }
}

pub struct Stub {
    /// The address to put into an endpoint, without a version segment.
    pub address: String,
    seen: Arc<Mutex<Vec<Seen>>>,
    most_open: Arc<AtomicUsize>,
}

impl Stub {
    pub fn seen(&self) -> Vec<Seen> {
        self.seen.lock().expect("the list of requests").clone()
    }

    /// The most requests that were open at the same moment: received and not
    /// yet answered.
    pub fn most_open(&self) -> usize {
        self.most_open.load(Ordering::SeqCst)
    }
}

/// A reply in the first request style, with the text as one string, naming
/// the model `stub-model`.
pub fn chat_reply(text: &str, finish: &str) -> String {
    chat_reply_named(text, finish, Some("stub-model"))
}

/// The same with a model name of the stub's own, or with no name at all.
pub fn chat_reply_named(text: &str, finish: &str, name: Option<&str>) -> String {
    let mut reply = serde_json::json!({
        "id": "stub", "object": "chat.completion", "created": 0,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": finish}],
        "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18,
                  "prompt_tokens_details": {"cached_tokens": 4},
                  "completion_tokens_details": {"reasoning_tokens": 5}},
    });
    if let Some(name) = name {
        reply["model"] = name.into();
    }
    reply.to_string()
}

/// The same with the text delivered in parts, the model's reasoning first.
pub fn chat_reply_in_parts(parts: &[&str]) -> String {
    let mut content = vec![serde_json::json!({
        "type": "thinking", "thinking": [{"type": "text", "text": "reasoning that is not the answer"}]
    })];
    content.extend(
        parts
            .iter()
            .map(|part| serde_json::json!({"type": "text", "text": part})),
    );
    serde_json::json!({
        "id": "stub", "object": "chat.completion", "created": 0, "model": "stub-model",
        "choices": [{"index": 0, "message": {"role": "assistant", "content": content}, "finish_reason": "stop"}],
        "usage": {"prompt_tokens": 11, "completion_tokens": 7, "total_tokens": 18},
    })
    .to_string()
}

/// A reply in the second request style.
pub fn message_reply(text: &str) -> String {
    serde_json::json!({
        "id": "stub", "type": "message", "role": "assistant", "model": "stub-model",
        "content": [{"type": "text", "text": text}],
        "stop_reason": "end_turn",
        "usage": {"input_tokens": 9, "output_tokens": 3},
    })
    .to_string()
}

pub fn ok(body: String) -> Answer {
    (200, "", body)
}

/// What the stub answers to the request it was sent, the `index`-th one,
/// and how long it holds the answer.
type Respond = dyn Fn(&Seen, usize) -> (Answer, Duration) + Send + Sync;

/// Serves the script on a local port until the test process ends.
pub fn start(script: Vec<Answer>) -> Stub {
    start_holding(script, Duration::ZERO)
}

/// The same, holding every request for `hold` before it is answered. Each
/// request is served on its own thread, so that a second request sent while
/// the first is held would be seen as open beside it.
pub fn start_holding(script: Vec<Answer>, hold: Duration) -> Stub {
    serve_with(Arc::new(move |_: &Seen, index: usize| {
        (script[index.min(script.len() - 1)].clone(), hold)
    }))
}

fn serve_with(respond: Arc<Respond>) -> Stub {
    let listener = TcpListener::bind("127.0.0.1:0").expect("a local port");
    let address = format!("http://{}", listener.local_addr().expect("an address"));
    let seen = Arc::new(Mutex::new(Vec::new()));
    let most_open = Arc::new(AtomicUsize::new(0));
    let (list, most) = (seen.clone(), most_open.clone());
    let open = Arc::new(AtomicUsize::new(0));
    std::thread::spawn(move || {
        for stream in listener.incoming() {
            let Ok(stream) = stream else { continue };
            let (list, most, respond, open) =
                (list.clone(), most.clone(), respond.clone(), open.clone());
            std::thread::spawn(move || {
                most.fetch_max(open.fetch_add(1, Ordering::SeqCst) + 1, Ordering::SeqCst);
                serve(stream, &list, &*respond);
                open.fetch_sub(1, Ordering::SeqCst);
            });
        }
    });
    Stub {
        address,
        seen,
        most_open,
    }
}

/// Reads one request, keeps it, and answers it.
fn serve(mut stream: TcpStream, list: &Mutex<Vec<Seen>>, respond: &Respond) {
    let mut buffer = Vec::new();
    let mut chunk = [0_u8; 4096];
    let body_start = loop {
        let Ok(n) = stream.read(&mut chunk) else {
            break None;
        };
        if n == 0 {
            break None;
        }
        buffer.extend_from_slice(&chunk[..n]);
        if let Some(at) = buffer.windows(4).position(|w| w == b"\r\n\r\n") {
            break Some(at + 4);
        }
    };
    let Some(body_start) = body_start else {
        return;
    };
    let head = String::from_utf8_lossy(&buffer[..body_start]).into_owned();
    let length: usize = head
        .to_lowercase()
        .lines()
        .find_map(|l| l.strip_prefix("content-length:").map(str::to_owned))
        .and_then(|v| v.trim().parse().ok())
        .unwrap_or(0);
    while buffer.len() < body_start + length {
        let Ok(n) = stream.read(&mut chunk) else {
            break;
        };
        if n == 0 {
            break;
        }
        buffer.extend_from_slice(&chunk[..n]);
    }
    let seen = Seen {
        line: head.lines().next().unwrap_or_default().to_owned(),
        head: head.clone(),
        body: String::from_utf8_lossy(&buffer[body_start..]).into_owned(),
    };
    let index = {
        let mut list = list.lock().expect("the list of requests");
        list.push(seen.clone());
        list.len() - 1
    };
    let ((status, headers, body), hold) = respond(&seen, index);
    let reply = format!(
        "HTTP/1.1 {status} X\r\ncontent-type: application/json\r\n{headers}content-length: {}\r\nconnection: close\r\n\r\n{body}",
        body.len()
    );
    std::thread::sleep(hold);
    let _ = stream.write_all(reply.as_bytes());
}

/// How the scripted endpoint answers the built-in task set. Nothing is
/// drawn: each setting is a fixed pattern over the requests.
#[derive(Clone, Debug)]
pub struct Behaviour {
    /// The model names it reports, one request after another in turn; none
    /// named when empty.
    pub names: Vec<String>,
    /// Of every `.1` requests, the first `.0` are refused with status 500.
    pub refused: (usize, usize),
    /// Of every `.1` first requests of a trial, the first `.0` get a reply
    /// that is not an answer. A repair is always answered well.
    pub first_wrong: (usize, usize),
    /// How long each request is held before it is answered.
    pub hold: Duration,
    /// The endpoint's own output limit in tokens of four characters: a
    /// longer reply is cut there and ends with "length".
    pub output_limit: Option<usize>,
}

impl Default for Behaviour {
    /// The unchanged endpoint: every first reply is an answer.
    fn default() -> Self {
        Behaviour {
            names: vec!["stub-model-1".to_owned()],
            refused: (0, 1),
            first_wrong: (0, 1),
            hold: Duration::ZERO,
            output_limit: None,
        }
    }
}

struct Script {
    behaviour: Behaviour,
    requests: usize,
    firsts: usize,
}

/// A stub that answers the built-in set as its behaviour says; the
/// behaviour can be changed between and during measurements.
pub struct Scripted {
    pub stub: Stub,
    script: Arc<Mutex<Script>>,
}

impl Scripted {
    /// A new behaviour, its patterns counted from the next request.
    pub fn set(&self, behaviour: Behaviour) {
        *self.script.lock().expect("the script") = Script {
            behaviour,
            requests: 0,
            firsts: 0,
        };
    }

    /// The requests it has received.
    pub fn requests(&self) -> usize {
        self.stub.seen().len()
    }
}

const REPAIR_MARK: &str = "A previous answer to this request was rejected.";
const NOT_AN_ANSWER: &str = "I could not work out the rewritten module for this request.";

/// The user's text of a request in the first style.
fn user_text(seen: &Seen) -> String {
    let request: serde_json::Value = serde_json::from_str(&seen.body).unwrap_or_default();
    request["messages"]
        .as_array()
        .into_iter()
        .flatten()
        .filter(|message| message["role"] == "user")
        .filter_map(|message| message["content"].as_str())
        .collect::<Vec<_>>()
        .join("\n")
}

fn respond(script: &mut Script, user: &str) -> (Answer, Duration) {
    let b = &script.behaviour;
    let (request, hold) = (script.requests, b.hold);
    script.requests += 1;
    if request % b.refused.1 < b.refused.0 {
        let said = r#"{"error": {"message": "the stub refused this request"}}"#;
        return ((500, "", said.to_owned()), hold);
    }
    let wrong = !user.contains(REPAIR_MARK) && {
        script.firsts += 1;
        (script.firsts - 1) % b.first_wrong.1 < b.first_wrong.0
    };
    let b = &script.behaviour;
    let text = match built_in::good_for(user) {
        Some(good) if !wrong => good,
        _ => NOT_AN_ANSWER.to_owned(),
    };
    let (text, finish) = match b.output_limit {
        Some(limit) if text.len().div_ceil(4) > limit => {
            (text.chars().take(limit * 4).collect(), "length")
        }
        _ => (text, "stop"),
    };
    let name = (!b.names.is_empty()).then(|| b.names[request % b.names.len()].as_str());
    (ok(chat_reply_named(&text, finish, name)), hold)
}

/// Serves the built-in set as the behaviour says, the unchanged endpoint
/// first.
pub fn start_scripted() -> Scripted {
    let script = Arc::new(Mutex::new(Script {
        behaviour: Behaviour::default(),
        requests: 0,
        firsts: 0,
    }));
    let shared = script.clone();
    let stub = serve_with(Arc::new(move |seen: &Seen, _: usize| {
        respond(&mut shared.lock().expect("the script"), &user_text(seen))
    }));
    Scripted { stub, script }
}

/// The unchanged scripted stub as measured: every first reply passes and
/// each call takes `seconds`.
pub fn unchanged(trials: u32, seconds: f64) -> lesscode_model::guard::Observed {
    lesscode_model::guard::Observed {
        trials,
        not_run: 0,
        first_passed: trials,
        passed: trials,
        calls: trials,
        answered: trials,
        cut_off: 0,
        call_seconds: vec![seconds; trials as usize],
        reported: vec!["stub-model-1".to_owned()],
    }
}

/// Writes to `path` a reference of the built-in set on the scripted stub at
/// `address`, for the endpoint file of `binary::EndpointFile`. It is
/// scripted, not measured: at each size one measurement's calls took 0.25 s
/// and the others' 0.05 s, so the time tolerance is 4.1. A call of up to a
/// quarter of a second is as at the reference, on a busy test machine too,
/// and one of 0.4 s is not.
pub fn write_reference(address: &str, path: &std::path::Path) {
    use lesscode_model::reference::{Reference, fingerprint, write};
    let endpoint = lesscode_core::regenerator::Endpoint::new(
        "openai",
        &format!("{address}/v1"),
        "stub-model",
        "a key that is not part of the fingerprint",
    );
    let (set, _) = lesscode_model::taskset::built_in().expect("the built-in set");
    let with_one_slow = |trials: u32, count: usize| {
        let mut all = vec![unchanged(trials, 0.05); count - 1];
        all.push(unchanged(trials, 0.25));
        all
    };
    let spread = std::collections::BTreeMap::from([
        (5, with_one_slow(5, 20)),
        (20, with_one_slow(20, 11)),
        (40, with_one_slow(40, 10)),
    ]);
    let repairs = lesscode_model::repair::REPAIRS;
    let reference = Reference::new("built-in", fingerprint(&set, repairs, &endpoint), spread);
    write(path, &reference).expect("the reference is written");
}
