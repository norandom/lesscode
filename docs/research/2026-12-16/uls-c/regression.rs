use qrcode::bits::Bits;
use qrcode::types::{QrError, Version};

#[test]
fn overflow_keeps_indicator() {
    let mut bits = Bits::new(Version::Micro(2));
    assert_eq!(bits.push_alphanumeric_data(b"ABCDEFGH"), Err(QrError::DataTooLong));
    assert_eq!(bits.len(), 1);
    assert_eq!(bits.into_bytes(), [128]);
}
