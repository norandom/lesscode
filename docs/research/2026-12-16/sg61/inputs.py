"""Independent bit-string expectations for the reviewed alphanumeric calls."""
from itertools import product

ALPHABET = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"


def widths(version):
    if version < 0:
        return -version - 1, 1 - version
    return 4, 9 if version < 10 else 11 if version < 27 else 13


def expected(version, prior, data):
    mode, length = widths(version)
    bits = ""
    for payload in ([b"A", data] if prior else [data]):
        if version == -1:
            status = "Err(UnsupportedCharacterSet)"
            break
        bits += format(1 if version < 0 else 2, f"0{mode}b")
        if len(payload) >= 1 << length:
            status = "Err(DataTooLong)"
            break
        bits += format(len(payload), f"0{length}b")
        digits = [ALPHABET.index(c) for c in payload]
        pairs = zip(digits[::2], digits[1::2])
        bits += "".join(format(45 * x + y, "011b") for x, y in pairs)
        if len(digits) % 2:
            bits += format(digits[-1], "06b")
        status = "Ok(())"
    padded = bits + "0" * (-len(bits) % 8)
    raw = bytes(int(padded[i:i+8], 2) for i in range(0, len(padded), 8))
    return f"{status}|{len(bits)}|{raw.hex()}"


def panel():
    cases = {}
    for size in (1, 2):
        for chars in product(ALPHABET, repeat=size):
            cases[1, 0, bytes(chars)] = "alphabet"
    for version in (-1, -2, -3, -4, 1, 9, 10, 26, 27, 40):
        limit = 1 << widths(version)[1]
        for prior in (0, 1):
            if version == -1 and prior:
                continue
            for data in (b"", b"A", b"AC-42", b" $%*+-./:", b"12AB"):
                cases.setdefault((version, prior, data), "example")
            for n in (limit-1, limit, limit+1):
                cases[version, prior, b"A"*n] = "length"
    for byte in range(256):
        if byte not in ALPHABET:
            cases[1, 0, bytes([byte])] = "diagnostic"
    return [(v, p, data.hex(), kind, expected(v, p, data) if kind != "diagnostic" else "-")
            for (v, p, data), kind in cases.items()]


if __name__ == "__main__":
    for row in panel():
        print(*row, sep="\t")
