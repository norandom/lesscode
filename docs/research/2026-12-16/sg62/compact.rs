use qrcode::{bits::Bits, Version};

#[test]
fn punctuation() {
    for (symbol, expected) in [
        (b'$', [0x20, 0x0c, 0xa0]),
        (b'%', [0x20, 0x0c, 0xc0]),
        (b'*', [0x20, 0x0c, 0xe0]),
        (b'+', [0x20, 0x0d, 0x00]),
        (b'.', [0x20, 0x0d, 0x40]),
        (b'/', [0x20, 0x0d, 0x60]),
        (b':', [0x20, 0x0d, 0x80]),
    ] {
        let mut bits = Bits::new(Version::Normal(1));
        bits.push_alphanumeric_data(&[symbol]).unwrap();
        assert_eq!(bits.len(), 19, "symbol {}", symbol as char);
        assert_eq!(bits.into_bytes(), expected, "symbol {}", symbol as char);
    }
}
