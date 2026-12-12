"""One-based inclusive responsibility spans. Also count complete touched files."""
import ast
import json
from pathlib import Path

before = {
    "app": [(35, 35), (43, 43), (81, 81), (273, 279), (281, 328)],
    "blueprints": [(5, 5), (8, 9), (14, 15), (18, 18), (55, 102)],
    "helpers": [(394, 404), (533, 574)],
    "sansio/blueprints": [(323, 328)],
}
after = {
    "app": [(42, 42), (80, 80), (272, 278)],
    "blueprints": [(7, 7), (13, 13)],
    "helpers": [(8, 8), (395, 405), (534, 575), (578, 624)],
    "sansio/blueprints": [(323, 328)],
}


def count(root, scopes, whole):
    physical = statements = decisions = docs = 0
    for name, spans in scopes.items():
        if whole and name.startswith("sansio/"):
            continue
        source = (Path(root) / "src/flask" / (name + ".py")).read_text()
        lines = set(range(1, len(source.splitlines()) + 1)) if whole else {
            i for a, b in spans for i in range(a, b + 1)
        }
        physical += len(lines)
        for node in ast.walk(ast.parse(source)):
            if getattr(node, "lineno", None) not in lines:
                continue
            if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
                    and isinstance(node.value.value, str)):
                docs += node.end_lineno - node.lineno + 1
                continue
            statements += isinstance(node, ast.stmt)
            decisions += isinstance(node, (ast.If, ast.IfExp, ast.For, ast.While, ast.ExceptHandler))
            if isinstance(node, ast.BoolOp):
                decisions += len(node.values) - 1
    return dict(lines=physical, string_lines=docs, statements=statements, decisions=decisions)


for whole in (False, True):
    print(json.dumps(dict(whole_files=whole, original=count("/original", before, whole),
                          candidate=count("/trial", after, whole))))
