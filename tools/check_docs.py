"""Select native CI from the complete Git diff and check repository Markdown links."""

import os
import posixpath
import re
import subprocess
import sys
from functools import cache
from pathlib import Path
from urllib.parse import unquote, urlsplit


def documentation(path: str) -> bool:
    # Dagger consumes these as test inputs, including the Markdown guide.
    if path == "docs/experiments/annotation-driver/pack-guide-v3.md" or path.startswith(
        "docs/examples/report-set/"
    ):
        return False
    if path.startswith(("docs/images/", "docs/figures/")):
        return path.endswith((".png", ".jpg", ".jpeg", ".svg", ".webp", ".gif"))
    if path.startswith(("docs/", ".kiro/")):
        return path.endswith(".md")
    return path in {
        "README.md", "AGENTS.md", "native/README.md", "native/LICENSES.md", "model/LICENSES.md"
    }


def git_paths(*args: str) -> set[str]:
    data = subprocess.check_output(["git", *args])
    return {os.fsdecode(name) for name in data.split(b"\0") if name}


def changed_paths(base: str) -> set[str]:
    if not base or not base.strip("0"):
        return set()  # Manual run or new branch. Require full qualification.
    try:
        # Count both sides of renames, even when code moves into docs/.
        return git_paths("diff", "--name-only", "--no-renames", "-z", base, "HEAD", "--")
    except subprocess.CalledProcessError:
        print("Cannot compare the previous revision. Running all native checks.")
        return set()


def markdown(path: str) -> str:
    return re.sub(r"^(`{3,}|~{3,})[^\n]*\n.*?^\1[ \t]*$", "",
                  Path(path).read_text(encoding="utf-8"), flags=re.M | re.S)


@cache
def anchors(path: str) -> set[str]:
    text = markdown(path)
    names = set(re.findall(r'<a\s+(?:name|id)="([^"]+)"', text))
    for title in re.findall(r"^#+ +(.+)$", text, re.M):
        title = re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", title)
        slug = re.sub(r"[^\w -]", "", title.strip().lower()).replace(" ", "-")
        name, suffix = slug, 0
        while name in names:
            suffix += 1
            name = f"{slug}-{suffix}"
        names.add(name)
    return names


def destination(page: str, link: str) -> tuple[str, str] | None:
    url = urlsplit(link)
    path = unquote(url.path)
    if url.netloc == "github.com" and path.rstrip("/") == "/norandom/lesscode":
        path = "/README.md"
    elif url.netloc == "github.com" and path.startswith(
        ("/norandom/lesscode/blob/main/", "/norandom/lesscode/tree/main/")
    ):
        path = "/" + path.split("/", 5)[5]
    elif url.scheme or url.netloc:
        return None
    target = posixpath.join(posixpath.dirname(page), path) if path else page
    return posixpath.normpath(target).lstrip("/"), unquote(url.fragment)


def check_links(files: set[str], changed: set[str]) -> int:
    # Recheck the public guides even when a target is renamed or deleted.
    guides = {p for p in files if re.fullmatch(r"(?:docs/|native/)?[^/]+\.md", p)}
    guides.update({"docs/evidence/README.md", "docs/research/README.md"})
    directories = {str(d) for f in files for d in Path(f).parents}
    errors = 0
    pages = sorted(p for p in (guides | changed) & files if p.endswith(".md"))
    print(f"Checking links in {len(pages)} Markdown files.")
    for page in pages:
        for link in re.findall(r"\]\(([^ )\n]+)", markdown(page)):
            local = destination(page, link)
            if local is None:
                continue
            target, fragment = local
            if target not in files and target not in directories:
                print(f"{page}: missing target {link}")
                errors += 1
            elif fragment and target.endswith(".md") and fragment not in anchors(target):
                print(f"{page}: missing anchor {link}")
                errors += 1
    return errors


def main(base: str) -> int:
    changed = changed_paths(base)
    native = not changed or not all(map(documentation, changed))
    print("Full native checks" if native else "Documentation only. Skipping native jobs.")
    if output := os.environ.get("GITHUB_OUTPUT"):
        with open(output, "a", encoding="utf-8") as stream:
            print(f"native={str(native).lower()}", file=stream)
    errors = check_links(git_paths("ls-files", "-z"), changed)
    print(f"Broken repository links: {errors}")
    return int(bool(errors))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else ""))
