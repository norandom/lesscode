use qrcode::{bits::Bits, Version};

const SYMBOLS: &[u8] = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:";

fn check(data: &[u8], value: usize, len: usize) {
    let mut bits = Bits::new(Version::Normal(1));
    bits.push_alphanumeric_data(data).unwrap();

    // Mode 2 occupies four bits, followed by a nine-bit count and the payload.
    let word = (2u32 << 20) | (data.len() as u32) << 11 | (value as u32) << (24 - len);
    assert_eq!(bits.len(), len, "{data:?}");
    assert_eq!(bits.into_bytes(), word.to_be_bytes()[1..], "{data:?}");
}

#[test]
fn singles() {
    for (value, &byte) in SYMBOLS.iter().enumerate() {
        check(&[byte], value, 19);
    }
}

#[test]
fn pairs() {
    for value in 0..45 * 45 {
        check(&[SYMBOLS[value / 45], SYMBOLS[value % 45]], value, 24);
    }
}
