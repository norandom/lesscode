//! Queue of bounded stream-comparison cases. The caller admits novel observations.
use libafl::{
    corpus::{Corpus, InMemoryCorpus, Testcase},
    inputs::BytesInput,
    schedulers::{QueueScheduler, Scheduler},
    state::HasCorpus,
};
use std::io::{self, BufRead, Write};

#[derive(Default)]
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

fn main() {
    let mut pool = Pool::default();
    let mut queue = QueueScheduler::new();
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        if let Some(word) = line.strip_prefix("add ") {
            let id = pool
                .0
                .add(Testcase::new(BytesInput::new(word.as_bytes().to_vec())))
                .unwrap();
            queue.on_add(&mut pool, id).unwrap();
            println!("ok");
        } else {
            assert_eq!(line, "next");
            let id = queue.next(&mut pool).unwrap();
            let entry = pool.0.get(id).unwrap().borrow();
            let bytes = entry.input().as_ref().unwrap().as_ref();
            println!("{}", std::str::from_utf8(bytes).unwrap());
        }
        io::stdout().flush().unwrap();
    }
}
