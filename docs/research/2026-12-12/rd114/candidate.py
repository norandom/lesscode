"""One disposable candidate in /trial. Never write into /original."""
from pathlib import Path

root = Path("/trial/src/flask")
a, b, h = [root / f"{name}.py" for name in ("app", "blueprints", "helpers")]
app, bp, helpers = [p.read_text() for p in (a, b, h)]
methods = app[app.index("    def get_send_file_max_age"):app.index("    def open_resource")]
assert methods in bp
body = methods.replace("        Note this is a duplicate of the same method in the Flask\n        class.\n\n", "")
mixin = """class _StaticFiles:
    if t.TYPE_CHECKING:
        has_static_folder: bool
        static_folder: str | None

""" + body
for file, text, base in [(a, app, "App"), (b, bp, "SansioBlueprint")]:
    text = text.replace(methods, "").replace("from .globals import current_app\n", "")
    text = text.replace("from .helpers import send_from_directory", "from .helpers import _StaticFiles")
    text = text.replace(f"({base}):", f"({base}, _StaticFiles):")
    if file == b:
        text = text.replace("from datetime import timedelta\n", "")
        text = text.replace("if t.TYPE_CHECKING:  # pragma: no cover\n    from .wrappers import Response\n\n", "")
    file.write_text(text)
helpers = helpers.replace("from datetime import datetime\n", "from datetime import datetime\nfrom datetime import timedelta\n")
h.write_text(helpers.replace("def get_root_path(", mixin + "def get_root_path("))
