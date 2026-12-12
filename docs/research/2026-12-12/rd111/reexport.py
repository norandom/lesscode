"""One witnessed package hop over the RD2 projection."""
import json
from pathlib import Path


def follow(case, witnesses):
    name = case["seed"].split(".")[-1]
    aliases = {path.removeprefix("src/").removesuffix("/__init__.py").replace("/", ".")
               + "." + name: [path, line] for path, line in witnesses}
    return [site + [aliases[site[-1]]] for site in case["other_spellings"] if site[-1] in aliases]


cases = json.loads(Path(__file__).with_name("results.json").read_text())
for case in cases:
    assert not follow(case, [])
    found = follow(case, case["exports"])
    print(json.dumps([case["seed"], found]))
click, its, werk = cases
assert [r[3] for r in follow(click, click["exports"])] == list(range(104, 109))
assert not follow(its, its["exports"]) and not follow(werk, werk["exports"])
assert click["exports"] == [["src/click/__init__.py", 69]]
assert its["exports"] == [["src/itsdangerous/__init__.py", 5]]
assert click["possible_reads"] == [["src/click/exceptions.py", "FileError.__init__",
                                    268, 273, "self.ui_filename", "format_message", 278]]
assert its["controls"] == ["file set differs", "stale src/itsdangerous/encoding.py"]
assert [[32, "itsdangerous.encoding.want_bytes"], [36, "base64.urlsafe_b64decode"],
        [38, "itsdangerous.exc.BadData"]] == [r for r in its["outgoing"] if r[0] != 33]
assert werk["outgoing"][-2:] == [[99, "werkzeug.sansio.utils.host_is_trusted"],
                                 [100, "werkzeug.exceptions.SecurityError"]]
assert {(r[1], r[2]) for r in click["callers"]} == {
    ("File.convert", 704), ("Path.convert", 857), ("FileError.__init__", 268),
    ("LazyFile.__repr__", 143)}
assert {(r[1], r[2], r[3]) for r in its["callers"]} == {
    ("Signer.verify_signature", 227, 230), ("TimestampSigner.unsign", 72, 113),
    ("URLSafeSerializerMixin.load_payload", 23, 37), ("test_base64", 18, 21),
    ("test_base64_bad", 25, 27)}
assert {(r[1], r[2], r[3]) for r in werk["callers"]} == {
    ("Request.host", 230, 234), ("get_host", 86, 106), ("test_get_host", 31, 37)}
