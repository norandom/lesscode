"""Reconstruct the native threshold_preflight.rs declaration without running the specimen."""
import json, os, subprocess
from pathlib import Path

os.environ.update(GIT_AUTHOR_DATE="2026-12-17T12:00:00Z", GIT_COMMITTER_DATE="2026-12-17T12:00:00Z")
base = "965b1551938a27ec3e44e23301e50b833800e7e7"
observations = "requests judgments counts stop verdict explanation text json exit stderr".split()
scope = json.loads(Path("sg/reviewed/a/scope.json").read_text())

def make(name):
    repo = Path(name)
    def git(*args):
        return subprocess.check_output(["git", "-c", "user.name=test", "-c",
            "user.email=test@example.invalid", *args], cwd=repo, text=True).strip()
    subprocess.run(["git","clone","-qn","sg/reviewed/a/history.bundle",name],check=True)
    git("checkout","-q","--detach",base)
    git("checkout","-qb","main")
    (repo/"review").mkdir()
    (repo/"review/project.rs").write_bytes(Path("sg/reviewed/engine/src/domain.rs").read_bytes())
    def commit(file, data):
        path = repo/file
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(json.dumps(data,sort_keys=True,indent=2))
        git("add","-f",file,"review/project.rs")
        git("commit","-qm",file)
        print(name,git("rev-parse","HEAD"),git("rev-parse","HEAD^{tree}"))
    pairs = [dict(component="trial",location=f,language="rust",observations=observations,
                  crossing=(name=="bridge" and f=="src/main.rs")) for f in scope["files"]]
    common = dict(branch="step/share",step="share",observer="trial-counts-v1")
    commit(".kiro/observers.json",[dict(common,schema=1,sources=["src"],tests=scope["test_paths"],
        build_inputs=["Cargo.toml","Cargo.lock"],observer_source="src/main.rs",
        projection="review/project.rs",pairs=pairs,tools={"rustc":"1.98.1","cargo-nextest":"0.9.143"})])
    git("checkout","-qb","step/share")
    run = {k:scope[k] for k in ("invalid_output_patterns","runner_evidence_patterns",
                               "timeout_floor_s","timeout_ceiling_s")}
    commit(".kiro/specs/share/step.json",dict(common,spec="share",base="main",language="rust",
        scope=scope["files"],test_paths=scope["test_paths"],test=scope["test"],run=dict(run,workers=1),
        focus=scope["functions"],outputs=dict(ledger=".kiro/steps/ledger.jsonl",
        verdict=".kiro/specs/share/verdict.json",evidence=".kiro/specs/share/evidence.json")))
    assert not git("status","--porcelain")

if __name__=="__main__":
    make("rust")
    make("bridge")
