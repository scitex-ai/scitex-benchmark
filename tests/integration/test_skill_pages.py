"""Every Python example of the skill pages and the README runs, each on its own."""

import re
import subprocess
import sys
from pathlib import Path

import pytest

import scitex_benchmark

ROOT = Path(__file__).resolve().parents[2]
SKILLS = Path(scitex_benchmark.__file__).parent / "_skills" / "scitex-benchmark"
EXAMPLES = [
    pytest.param(code, id=f"{page.name}-{number}")
    for page in [*sorted(SKILLS.glob("*.md")), ROOT / "README.md"]
    for number, code in enumerate(
        re.findall(r"```python\n(.*?)```", page.read_text("utf-8"), re.S)
    )
]


@pytest.mark.parametrize("code", EXAMPLES)
def test_example_runs_in_a_new_interpreter(code, tmp_path):
    # Arrange
    script = tmp_path / "example.py"
    script.write_text(code, encoding="utf-8")
    # Act
    done = subprocess.run(
        [sys.executable, str(script)],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
    )
    # Assert
    assert done.returncode == 0, done.stderr


def test_api_page_names_every_public_name():
    # Arrange
    page = (SKILLS / "03_python-api.md").read_text("utf-8")
    # Act
    missing = [
        n
        for n in scitex_benchmark.__all__
        if f"`{n}" not in page and n != "__version__"
    ]
    # Assert
    assert missing == []


if __name__ == "__main__":
    import os

    pytest.main([os.path.abspath(__file__)])
