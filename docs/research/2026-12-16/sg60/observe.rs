use std::io::{self, BufRead};
use std::time::UNIX_EPOCH;

fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    for line in io::stdin().lock().lines() {
        let input = line.unwrap();
        match std::panic::catch_unwind(|| httpdate::parse_http_date(&input)) {
            Ok(Ok(t)) => println!("{}", t.duration_since(UNIX_EPOCH).unwrap().as_secs()),
            Ok(Err(_)) => println!("err"),
            Err(_) => println!("panic"),
        }
    }
}
