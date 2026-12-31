"""Tầng trên được gọi tầng dưới, tầng dưới không được gọi ngược lên."""
import ast
from pathlib import Path

import fia

LAYERS = ["presentation", "application", "services", "devices"]
ROOT = Path(fia.__file__).parent


def imported_layers(path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        names = []
        if isinstance(node, ast.ImportFrom) and node.module:
            names = [node.module]
        elif isinstance(node, ast.Import):
            names = [alias.name for alias in node.names]
        for name in names:
            parts = name.split(".")
            if parts[0] == "fia" and len(parts) > 1 and parts[1] in LAYERS:
                yield parts[1]


def test_layers_only_import_downwards():
    for level, layer in enumerate(LAYERS):
        files = list((ROOT / layer).glob("*.py"))
        assert files
        for path in files:
            for target in imported_layers(path):
                assert LAYERS.index(target) >= level, f"{path.name} import tầng {target}"
