//! The stand-in endpoint: a local server in the first request style whose behaviour is set from
//! outside. Per request it picks the task of the built-in set by its function names and answers with
//! a passing answer or with a reply that is not the answer's shape, by a seeded draw.

use serde_json::{Value, json};
use std::io::{Read, Write};
use std::net::{TcpListener, TcpStream};
use std::sync::{Arc, Mutex};
use std::time::Duration;

/// How the stand-in behaves. Changed between measurements, never during one.
#[derive(Clone, Debug)]
pub struct Settings {
    pub first_passes: f64,
    pub repair_passes: f64,
    pub hold_ms: u64,
    /// The endpoint's own output limit in tokens; a longer reply is cut there.
    pub cap_tokens: Option<u64>,
    /// The share of requests refused with status 500.
    pub refused: f64,
    pub name: String,
    /// Run N: the first reply's chance per task, in place of `first_passes`.
    pub per_task: Option<[f64; 4]>,
    /// Run N: the share of answers cut off at half their length.
    pub cut_share: f64,
    /// Run N: up to this much more hold per answer, drawn evenly.
    pub jitter_ms: u64,
}

impl Settings {
    pub fn reference() -> Settings {
        Settings {
            first_passes: 0.85,
            repair_passes: 0.80,
            hold_ms: 40,
            cap_tokens: None,
            refused: 0.0,
            name: "standin-1".to_owned(),
            per_task: None,
            cut_share: 0.0,
            jitter_ms: 0,
        }
    }

    /// The noisy base of run N.
    pub fn noisy() -> Settings {
        Settings {
            per_task: Some([0.95, 0.95, 0.85, 0.65]),
            refused: 0.01,
            cut_share: 0.01,
            jitter_ms: 60,
            ..Settings::reference()
        }
    }
}

struct State {
    settings: Settings,
    seed: u64,
}

#[derive(Clone)]
pub struct StandIn {
    pub address: String,
    state: Arc<Mutex<State>>,
}

impl StandIn {
    /// New settings and a new seed for the draws that follow.
    pub fn set(&self, settings: Settings, seed: u64) {
        let mut state = self.state.lock().unwrap();
        state.settings = settings;
        // A seed of zero would stay zero in xorshift.
        state.seed = seed.wrapping_mul(0x9E37_79B9_7F4A_7C15) | 1;
    }
}

/// A number in [0, 1) from the stand-in's generator (xorshift64*).
fn draw(state: &mut State) -> f64 {
    let mut x = state.seed;
    x ^= x >> 12;
    x ^= x << 25;
    x ^= x >> 27;
    state.seed = x;
    (x.wrapping_mul(0x2545_F491_4F6C_DD1D) >> 11) as f64 / (1u64 << 53) as f64
}

pub fn start() -> StandIn {
    let listener = TcpListener::bind("127.0.0.1:0").expect("a local port");
    let address = format!("http://{}", listener.local_addr().expect("an address"));
    let state = Arc::new(Mutex::new(State {
        settings: Settings::reference(),
        seed: 1,
    }));
    let shared = state.clone();
    std::thread::spawn(move || {
        for stream in listener.incoming() {
            let Ok(stream) = stream else { continue };
            let state = shared.clone();
            std::thread::spawn(move || serve(stream, &state));
        }
    });
    StandIn { address, state }
}

const REPAIR_MARK: &str = "A previous answer to this request was rejected.";
const NOT_AN_ANSWER: &str = "I could not work out the rewritten module for this request.";

/// What the stand-in sends back for one request body: status and body.
fn respond(body: &str, state: &Mutex<State>) -> (u16, String, Duration) {
    let request: Value = serde_json::from_str(body).unwrap_or(Value::Null);
    let user = request["messages"]
        .as_array()
        .into_iter()
        .flatten()
        .filter(|m| m["role"] == "user")
        .filter_map(|m| m["content"].as_str())
        .collect::<Vec<_>>()
        .join("\n");
    let mut state = state.lock().unwrap();
    let settings = state.settings.clone();
    let jitter = (draw(&mut state) * settings.jitter_ms as f64) as u64;
    let hold = Duration::from_millis(settings.hold_ms + jitter);
    if draw(&mut state) < settings.refused {
        let said = json!({"error": {"message": "the stand-in refused this request", "type": "server_error"}});
        return (500, said.to_string(), hold);
    }
    let task = crate::answers::task_of(&user);
    let passes = match (user.contains(REPAIR_MARK), settings.per_task, task) {
        (true, _, _) => settings.repair_passes,
        (false, Some(per_task), Some(index)) => per_task[index],
        (false, _, _) => settings.first_passes,
    };
    let good = draw(&mut state) < passes;
    let cut_by_chance = draw(&mut state) < settings.cut_share;
    drop(state);
    let text = match (task, good) {
        (Some(task), true) => crate::answers::good(task),
        (Some(_), false) => NOT_AN_ANSWER.to_owned(),
        (None, _) => "pong".to_owned(),
    };
    let tokens = (text.len() as u64).div_ceil(4);
    let (text, tokens, finish) = match settings.cap_tokens {
        Some(cap) if tokens > cap => {
            let cut: String = text.chars().take((cap * 4) as usize).collect();
            (cut, cap, "length")
        }
        _ if cut_by_chance => {
            let half: String = text.chars().take(text.chars().count() / 2).collect();
            let tokens = (half.len() as u64).div_ceil(4);
            (half, tokens, "length")
        }
        _ => (text, tokens, "stop"),
    };
    let reply = json!({
        "id": "standin", "object": "chat.completion", "created": 0, "model": settings.name,
        "choices": [{"index": 0, "message": {"role": "assistant", "content": text}, "finish_reason": finish}],
        "usage": {"prompt_tokens": (user.len() as u64).div_ceil(4), "completion_tokens": tokens,
                  "total_tokens": (user.len() as u64).div_ceil(4) + tokens},
    });
    (200, reply.to_string(), hold)
}

fn serve(mut stream: TcpStream, state: &Mutex<State>) {
    let mut buffer = Vec::new();
    let mut chunk = [0_u8; 8192];
    let body_start = loop {
        let Ok(n) = stream.read(&mut chunk) else {
            return;
        };
        if n == 0 {
            return;
        }
        buffer.extend_from_slice(&chunk[..n]);
        if let Some(at) = buffer.windows(4).position(|w| w == b"\r\n\r\n") {
            break at + 4;
        }
    };
    let head = String::from_utf8_lossy(&buffer[..body_start]).to_lowercase();
    let length: usize = head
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
    let body = String::from_utf8_lossy(&buffer[body_start..]).into_owned();
    let (status, body, hold) = respond(&body, state);
    std::thread::sleep(hold);
    let reply = format!(
        "HTTP/1.1 {status} X\r\ncontent-type: application/json\r\ncontent-length: {}\r\nconnection: close\r\n\r\n{body}",
        body.len()
    );
    let _ = stream.write_all(reply.as_bytes());
}
