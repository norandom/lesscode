"""Fixed to the reviewed match in keyboard-types 0.8.3. No test feedback."""
from hashlib import sha256
from pathlib import Path
import re


def digest(data):
    return sha256(data).hexdigest()


def changes(data):
    assert digest(data) == "f9bb4924b52ae0b11555e3dbccbb08de7c83cb5cc5c858ad601869fddf5bba43"
    sites = list(re.finditer(rb"=> ([0-9]+),$", data, re.M))
    sites = [m for m in sites if 75 <= data.count(b"\n", 0, m.start()) + 1 <= 116]
    assert len(sites) == 31
    for i, site in enumerate(sites):
        start, end = site.span(1)
        if i == 0:
            yield "equivalent", data[:end] + b"_u32" + data[end:]
            yield "invalid", data[:start] + b"4294967296" + data[end:]
        value = str(int(site[1]) + 1).encode()
        line = data.count(b"\n", 0, start) + 1
        yield str(line), data[:start] + value + data[end:]


def population():
    text = Path("keys/src/named_key.rs").read_text()
    variants = re.findall(r"^    (\w+),$", text.split("pub enum NamedKey {")[1].split("\n}")[0], re.M)
    assert len(set(variants)) == len(variants) == 307
    keys = [f"Key::Named(NamedKey::{v})" for v in variants]
    keys += [f"Key::Character(char::from({i}u8).to_string())" for i in range(128)]
    keys += [f'Key::Character("{s}".into())' for s in ("", "ab", "é")]
    return keys


IMPORTS = "#![allow(deprecated)]\nuse keyboard_types::{Key, NamedKey};\n"


def observer(keys):
    return (IMPORTS + "fn main() {\n    for key in [\n" +
            "".join(f"        {key},\n" for key in keys) +
            '    ] {\n        println!("{}", key.legacy_keycode());\n    }\n}\n')


def regression(witnesses):
    lines = [f"    assert_eq!({key}.legacy_keycode(), {value});\n" for key, value in witnesses]
    return IMPORTS + "\n#[test]\nfn legacy_codes() {\n" + "".join(lines) + "}\n"
