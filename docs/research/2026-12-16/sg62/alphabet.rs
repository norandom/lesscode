use qrcode::{bits::Bits, Version};

#[test]
fn alphanumeric_symbols() {
    let alphabet = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:";
    for (index, &symbol) in alphabet.iter().enumerate() {
        let mut bits = Bits::new(Version::Normal(1));
        bits.push_alphanumeric_data(&[symbol]).unwrap();

        // Four mode bits, nine length bits, six value bits and five padding bits.
        let word = (2u32 << 20) | (1 << 11) | ((index as u32) << 5);
        assert_eq!(bits.len(), 19, "symbol {}", symbol as char);
        assert_eq!(bits.into_bytes(), word.to_be_bytes()[1..], "symbol {}", symbol as char);
    }
}
