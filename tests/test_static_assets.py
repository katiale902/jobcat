"""Catch broken front-end assets that the Python tests cannot see."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

PACKAGE = Path(__file__).resolve().parents[1] / "src" / "jobcat"
STATIC = PACKAGE / "static"
TEMPLATES = PACKAGE / "templates"


def referenced_static_files():
    pattern = re.compile(r"url_for\(\s*'static'\s*,\s*filename\s*=\s*'([^']+)'")
    for template in TEMPLATES.glob("*.html"):
        for name in pattern.findall(template.read_text(encoding="utf-8")):
            yield template.name, name


@pytest.mark.parametrize("template, name", sorted(set(referenced_static_files())))
def test_referenced_static_file_exists(template, name):
    assert (STATIC / name).is_file(), f"{template} loads missing static/{name}"


@pytest.mark.parametrize("script", sorted(STATIC.glob("*.js")), ids=lambda p: p.name)
def test_script_is_javascript(script):
    source = script.read_text(encoding="utf-8").lstrip()
    assert not source.startswith("<"), f"{script.name} contains HTML, not JavaScript"
    node = shutil.which("node")
    if node:
        result = subprocess.run([node, "--check", str(script)], capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
