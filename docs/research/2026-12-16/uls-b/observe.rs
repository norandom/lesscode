mod bits;
mod cast;
mod optimize;
mod types;
use bits::Bits;
use types::{QrResult, Version};

struct Other;
impl Other {
    fn length_bits_count(self, _: Version) -> usize {
        panic!("unrelated namesake")
    }
}

fn observe(write: fn(&mut Bits, &[u8]) -> QrResult<()>, data: &[u8]) {
    let mut bits = Bits::new(Version::Micro(2));
    println!("before {}", bits.len());
    println!("{:?}", write(&mut bits, data));
    println!("after {} {:?}", bits.len(), bits.into_bytes());
}

fn main() {
    observe(Bits::push_alphanumeric_data, b"A");
    observe(Bits::push_alphanumeric_data, b"ABCDEFGH");
    if std::env::args().nth(1).unwrap() == "challenge" {
        observe(Bits::push_byte_data, b"ABCDEFGH");
    }
}
