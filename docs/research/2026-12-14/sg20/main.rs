//! Bounded functional history search. Only the scripted adapter socket is executed.
use libafl::{
    corpus::{Corpus, InMemoryCorpus, Testcase},
    inputs::BytesInput,
    observers::{MapObserver, OwnedMapObserver},
    schedulers::{QueueScheduler, Scheduler},
    state::HasCorpus,
};
use serde_json::{Value, json};
use sha2::{Digest, Sha256};
use std::{
    collections::BTreeSet,
    fs,
    io::{BufRead, BufReader, Write},
    os::unix::net::UnixStream,
    path::Path,
    process::Command,
    time::Instant,
};

type Word = Vec<u8>;
type Feature = (usize, u8, u8); // attempt, preceding retry (0 at start), observed event
const ARMS: [&str; 8] = [
    "uniform",
    "typed",
    "z3",
    "typed-z3",
    "afl",
    "hybrid",
    "guided-afl",
    "guided-hybrid",
];

struct Pool(InMemoryCorpus<BytesInput>);
impl HasCorpus<BytesInput> for Pool {
    type Corpus = InMemoryCorpus<BytesInput>;
    fn corpus(&self) -> &Self::Corpus {
        &self.0
    }
    fn corpus_mut(&mut self) -> &mut Self::Corpus {
        &mut self.0
    }
}

struct Rng(u64);
impl Rng {
    fn pick(&mut self, n: usize) -> usize {
        // SplitMix64, fixed across arms and platforms.
        self.0 = self.0.wrapping_add(0x9e3779b97f4a7c15);
        let mut x = self.0;
        x = (x ^ (x >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
        x = (x ^ (x >> 27)).wrapping_mul(0x94d049bb133111eb);
        ((x ^ (x >> 31)) % n as u64) as usize
    }
}
fn digits(w: &[u8]) -> String {
    w.iter().map(|b| char::from(b'0' + b)).collect()
}

struct Adapter {
    tx: UnixStream,
    rx: BufReader<UnixStream>,
}
impl Adapter {
    fn connect() -> Self {
        let tx = UnixStream::connect("/trial/adapter.sock").unwrap();
        Self {
            rx: BufReader::new(tx.try_clone().unwrap()),
            tx,
        }
    }
    fn run(&mut self, w: &[u8]) -> (Word, String) {
        writeln!(self.tx, "{}", digits(w)).unwrap();
        let mut line = String::new();
        assert!(self.rx.read_line(&mut line).unwrap() > 0);
        let record: Value = serde_json::from_str(&line).unwrap();
        let events: Word = record["attempts"]
            .as_array()
            .unwrap()
            .iter()
            .map(|a| {
                match (
                    a["stop_reason"].as_str().unwrap(),
                    a["admitted"].as_bool().unwrap(),
                ) {
                    ("complete", true) => 0,
                    ("complete", false) => 1,
                    ("cut_off", false) => 2,
                    ("refusal", false) => 3,
                    ("error", false) => 4,
                    other => panic!("unexpected {other:?}"),
                }
            })
            .collect();
        assert!(!events.is_empty() && w.starts_with(&events));
        (
            events,
            format!("{:x}", Sha256::digest(line.trim_end().as_bytes())),
        )
    }
}

fn features(trace: &[u8]) -> Vec<Feature> {
    trace
        .iter()
        .enumerate()
        .map(|(i, &e)| (i, if i == 0 { 0 } else { trace[i - 1] }, e))
        .collect()
}
fn missing(n: usize, seen: &BTreeSet<Feature>) -> Vec<Feature> {
    (0..n)
        .flat_map(|i| {
            (if i == 0 { 0..=0 } else { 1..=2 }).flat_map(move |p| (0..5).map(move |e| (i, p, e)))
        })
        .filter(|f| !seen.contains(f))
        .collect()
}
fn mutate(parent: &[u8], donor: &[u8], rng: &mut Rng) -> Word {
    let mut w = parent.to_vec();
    let i = rng.pick(w.len());
    match rng.pick(3) {
        0 => w[i] = rng.pick(5) as u8,
        1 => {
            let j = rng.pick(w.len());
            w.swap(i, j);
        }
        _ => w[..=i].copy_from_slice(&donor[..=i]),
    }
    w
}
fn guided(parent: &[u8], target: Feature, rng: &mut Rng) -> Word {
    let (i, p, e) = target;
    let mut w = parent.to_vec();
    for x in &mut w[..i] {
        if !matches!(*x, 1 | 2) {
            *x = 1 + rng.pick(2) as u8;
        }
    }
    if i > 0 {
        w[i - 1] = p;
    }
    w[i] = e;
    w
}
fn solve(parent: &[u8], target: Feature, prefix: &Path) -> Word {
    let (i, p, e) = target;
    let mut q = String::from("(set-option :timeout 5000)\n(set-logic QF_LIA)\n");
    for (j, &v) in parent.iter().enumerate() {
        q += &format!("(declare-const e{j} Int)\n(assert (and (<= 0 e{j}) (<= e{j} 4)))\n");
        if j < i {
            q += &format!("(assert (or (= e{j} 1) (= e{j} 2)))\n");
            if j + 1 < i && matches!(v, 1 | 2) {
                q += &format!("(assert (= e{j} {v}))\n");
            }
        } else if j > i {
            q += &format!("(assert (= e{j} {v}))\n");
        }
    }
    if i > 0 {
        q += &format!("(assert (= e{} {p}))\n", i - 1);
    }
    q += &format!(
        "(assert (= e{i} {e}))\n(check-sat)\n(get-value ({}))\n",
        (0..parent.len())
            .map(|j| format!("e{j}"))
            .collect::<Vec<_>>()
            .join(" ")
    );
    let path = prefix.with_extension("smt2");
    fs::write(&path, q).unwrap();
    let cmd = Command::new("/trial/z3/usr/bin/z3")
        .arg("-T:5")
        .arg(path)
        .output()
        .unwrap();
    fs::write(prefix.with_extension("out"), &cmd.stdout).unwrap();
    assert!(cmd.status.success());
    let result = String::from_utf8(cmd.stdout)
        .unwrap()
        .replace(['(', ')'], " ");
    let mut t = result.split_whitespace();
    assert_eq!(t.next(), Some("sat"));
    (0..parent.len())
        .map(|j| {
            assert_eq!(t.next().unwrap(), format!("e{j}"));
            t.next().unwrap().parse().unwrap()
        })
        .collect()
}
fn search(
    adapter: &mut Adapter,
    arm: &str,
    n: usize,
    seed: usize,
    plain: bool,
    out: &Path,
    file: &mut fs::File,
) {
    let budget = if n == 3 { 8 } else { 64 };
    let afl = arm.contains("afl") || arm.contains("hybrid");
    let smt = arm.contains("z3") || arm.contains("hybrid");
    let mut rng = Rng(seed as u64);
    let mut queue = QueueScheduler::new();
    let mut state = Pool(InMemoryCorpus::new());
    let mut parents: Vec<Word> = vec![];
    let mut previous: Option<usize> = None;
    let mut seen = BTreeSet::new();
    let mut witnesses = BTreeSet::new();
    let mut observer = OwnedMapObserver::new("adapter-depth-and-outcome", vec![0u8; n * 15]);
    let start = Instant::now();
    for step in 0..budget + 2 {
        assert!(
            start.elapsed().as_secs() < 30,
            "search deadline {arm}/{n}/{seed}"
        );
        let mut target = None;
        let mut used_solver = false;
        let mut parent_witness = false;
        let mut parent_word = None;
        let word = if step < 2 {
            vec![step as u8; n]
        } else {
            let parent = if afl && plain {
                let index = previous.map_or(0, |i| (i + 1) % parents.len());
                previous = Some(index);
                parents[index].clone()
            } else if afl {
                let id = queue.next(&mut state).unwrap();
                state
                    .0
                    .get(id)
                    .unwrap()
                    .borrow()
                    .input()
                    .as_ref()
                    .unwrap()
                    .as_ref()
                    .clone()
            } else {
                parents[rng.pick(parents.len())].clone()
            };
            parent_witness = witnesses.contains(&parent);
            parent_word = Some(digits(&parent));
            let gaps = missing(n, &seen);
            let query = smt && [budget / 2 + 2, budget * 3 / 4 + 2].contains(&step);
            if query && !gaps.is_empty() {
                let deepest = gaps.last().unwrap().0;
                let choices: Vec<_> = gaps.iter().copied().filter(|x| x.0 == deepest).collect();
                let goal = choices[rng.pick(choices.len())];
                target = Some(goal);
                used_solver = true;
                let path = out.join(format!("queries/{arm}-{n}-{seed}-{step}"));
                solve(&parent, goal, &path)
            } else if arm.starts_with("guided") && !gaps.is_empty() {
                let empty: Vec<_> = gaps
                    .iter()
                    .copied()
                    .filter(|(i, _, e)| !seen.iter().any(|(j, _, f)| i == j && e == f))
                    .collect();
                let choices = if empty.is_empty() { &gaps } else { &empty };
                let goal = choices[rng.pick(choices.len())];
                target = Some(goal);
                guided(&parent, goal, &mut rng)
            } else if arm == "uniform" || arm == "z3" {
                (0..n).map(|_| rng.pick(5) as u8).collect()
            } else {
                mutate(&parent, &parents[rng.pick(parents.len())], &mut rng)
            }
        };
        let (trace, hash) = adapter.run(&word);
        let observed = features(&trace);
        if let Some(goal) = target {
            assert!(observed.contains(&goal));
        }
        let old = seen.len();
        if afl && !plain {
            observer.reset_map().unwrap();
            for &(i, p, e) in &observed {
                observer.set(i * 15 + p as usize * 5 + e as usize, 1);
            }
            for (i, p, e) in missing(n, &seen) {
                if observer.get(i * 15 + p as usize * 5 + e as usize) > 0 {
                    seen.insert((i, p, e));
                }
            }
        } else {
            seen.extend(observed);
        }
        let admitted = seen.len() > old || step < 2;
        if admitted {
            parents.push(word.clone());
            if afl && !plain {
                let id = state
                    .0
                    .add(Testcase::new(BytesInput::new(word.clone())))
                    .unwrap();
                queue.on_add(&mut state, id).unwrap();
            }
            if used_solver {
                witnesses.insert(word.clone());
            }
        }
        let micros = start.elapsed().as_micros() as u64;
        assert!(micros <= 30_000_000);
        writeln!(
            file,
            "{}",
            json!({"arm":arm,"n":n,"seed":seed,"step":step,"word":digits(&word),
            "trace":digits(&trace),"record":hash,"micros":micros,"parent":parent_word,
            "from_witness":parent_witness,"z3":used_solver,"goal":target,"admitted":admitted})
        )
        .unwrap();
    }
}
fn main() {
    let mut adapter = Adapter::connect();
    for n in [3, 7] {
        assert_eq!(adapter.run(&vec![1; n]).0, vec![1; n]);
        assert_eq!(adapter.run(&vec![0; n]).0, vec![0]);
    }
    let plain = std::env::args().nth(1).as_deref() == Some("--plain-queue");
    let out = if plain {
        Path::new("/trial/plain")
    } else {
        Path::new("/trial/results")
    };
    let mut log = fs::File::create(out.join("streams.jsonl")).unwrap();
    for n in [3, 7] {
        for seed in 0..20 {
            for offset in 0..ARMS.len() {
                let arm = ARMS[(seed + offset) % ARMS.len()];
                if !plain || arm.contains("afl") || arm.contains("hybrid") {
                    search(&mut adapter, arm, n, seed, plain, out, &mut log);
                }
            }
        }
    }
    writeln!(adapter.tx, "end").unwrap();
}
