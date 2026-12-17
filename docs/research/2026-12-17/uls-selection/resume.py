from live import *
from run import verify_run

verify_run("protected")
state = selected(case("protected"), "protected")
v = read(logs / "protected" / verdict.name)
assert state["run"] == v["run"] and state["candidate"] == v["revision"]
assert state["step"] == v["step"] and state["status"] == "refused"
commit(case("protected"), "Publish refusal control")
pub(case("protected"), "protected", "HEAD", 1)
git(case("protected"), "bundle", "create", str(logs / "protected.bundle"), "main")
