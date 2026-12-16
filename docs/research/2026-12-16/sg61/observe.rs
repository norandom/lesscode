use qrcode::{bits::Bits, Version};
use std::io::{self, BufRead};

fn append(v: i16, prior: bool, data: &[u8]) -> String {
    let version = if v < 0 { Version::Micro(-v) } else { Version::Normal(v) };
    let mut bits = Bits::new(version);
    if prior {
        bits.push_alphanumeric_data(b"A").unwrap();
    }
    let status = bits.push_alphanumeric_data(data);
    let len = bits.len();
    let hex: String = bits.into_bytes().iter().map(|b| format!("{b:02x}")).collect();
    format!("{status:?}|{len}|{hex}")
}

fn main() {
    std::panic::set_hook(Box::new(|_| {}));
    for line in io::stdin().lock().lines() {
        let line = line.unwrap();
        let mut fields = line.split('\t');
        let v = fields.next().unwrap().parse().unwrap();
        let prior = fields.next().unwrap() == "1";
        let hex = fields.next().unwrap();
        let data: Vec<_> = (0..hex.len()).step_by(2)
            .map(|i| u8::from_str_radix(&hex[i..i+2], 16).unwrap()).collect();
        match std::panic::catch_unwind(|| append(v, prior, &data)) {
            Ok(value) => println!("{value}"),
            Err(_) => println!("panic"),
        }
    }
}
