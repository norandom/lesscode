"""Install Lesscode workflows for the current user, into a project or prepare Claude Desktop uploads."""

import argparse
import re
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

SOURCE = Path(__file__).resolve().parents[1] / ".agents" / "skills"
SKILLS = ("lesscode-discovery", "deconvolute", "refactor-in-steps",
          "protect-before-reduce", "untangle-state")
ROOTS = {
    "codex": ".agents/skills",
    "antigravity": ".agents/skills",
    "vibe": ".agents/skills",
    "opencode": ".agents/skills",
    "claude-code": ".claude/skills",
    "zcode": ".zcode/skills",
    "claude-desktop": "lesscode-uploads",
}


def contents(name):
    folder = SOURCE / name
    files = {path.relative_to(folder): path.read_bytes()
             for path in folder.rglob("*.md") if path.is_file()}
    if Path("SKILL.md") not in files:
        raise SystemExit(f"Missing skill in {folder}. Extract the entire archive.")
    return files


def global_roots(home, agents):
    if not agents:
        agents = ["codex"]
        for client, profile in (("claude-code", ".claude"), ("zcode", ".zcode"),
                                ("antigravity", ".gemini/config")):
            if (home / profile).is_dir():
                agents.append(client)
    return {".gemini/config/skills" if agent == "antigravity" else ROOTS[agent]
            for agent in agents}


def install(project, roots):
    skills = {name: contents(name) for name in SKILLS}
    # Several clients discover the same directory. Check all destinations before writing.
    pending = {}
    for root in sorted(roots):
        target = project / root
        if target.resolve() != target:
            raise SystemExit(f"Refusing redirected destination {target}")
        desktop = root == ROOTS["claude-desktop"]
        for name, files in skills.items():
            dest = target / (name + ".zip" if desktop else name)
            if dest.is_symlink():
                raise SystemExit(f"Refusing symbolic link {dest}")
            if dest.exists():
                if not desktop and all((dest / path).is_file() and
                                       (dest / path).read_bytes() == data
                                       for path, data in files.items()):
                    print(f"Already present {dest}")
                    continue
                raise SystemExit(f"Move {dest} aside first. No skills were written.")
            pending[dest] = files

    for dest, files in pending.items():
        dest.parent.mkdir(parents=True, exist_ok=True)
        if dest.suffix == ".zip":
            with ZipFile(dest, "x", ZIP_DEFLATED) as archive:
                for path, data in files.items():
                    # Each upload stands alone. Refer to sibling skills by name.
                    data = re.sub(rb"\[([a-z-]+)\]\(\.\./\1/SKILL\.md\)", rb"`\1`", data)
                    archive.writestr((Path(dest.stem) / path).as_posix(), data)
        else:
            dest.mkdir()
            for path, data in files.items():
                (dest / path).parent.mkdir(parents=True, exist_ok=True)
                (dest / path).write_bytes(data)
        print(f"Created {dest}")
    if ROOTS["claude-desktop"] in roots:
        print("Upload each ZIP separately in Claude's Skills settings.")
    print("Start a fresh session. Ask for lesscode-discovery and one complete responsibility.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--global", dest="personal", action="store_true",
                        help="install for this user, defaulting to shared and detected profiles")
    parser.add_argument("targets", nargs="*", metavar="TARGET",
                        help="project path unless global, then clients from " + ", ".join(ROOTS))
    args = parser.parse_args()
    agents = args.targets if args.personal else args.targets[1:]
    if set(agents) - ROOTS.keys():
        parser.error("Choose clients from " + ", ".join(ROOTS))
    if args.personal:
        if "claude-desktop" in agents:
            parser.error("Use a project directory for Claude Desktop uploads.")
        home = Path.home().resolve()
        install(home, global_roots(home, agents))
    else:
        if not agents or not Path(args.targets[0]).is_dir():
            parser.error("Choose an existing project directory and at least one client.")
        install(Path(args.targets[0]).resolve(), {ROOTS[agent] for agent in agents})
