import json
import os
from datetime import datetime
from importlib.metadata import distribution
from pathlib import Path
import subprocess
import sys
import sysconfig
import tempfile

import pomo
from pomo import SessionStore, progress_line
from pomo._vendor import cjktable


dist = distribution("pomo")
assert dist.version == pomo.__version__ == "1.0.1"
assert dist.metadata["Requires-Python"] == ">=3.9"
assert not dist.requires
assert dist.read_text("top_level.txt").split() == ["pomo"]
assert Path(pomo.__file__).resolve() == Path(
    dist.locate_file("pomo/__init__.py")).resolve()
assert any(
    ep.group == "console_scripts"
    and ep.name == "pomo"
    and ep.value == "pomo.cli:main"
    for ep in dist.entry_points
)
assert cjktable.__version__ == "0.2.0"
assert dist.locate_file("pomo/_vendor/cjktable/LICENSE").is_file()
assert "█" * 5 in progress_line(750, 1500, "写作", width=10)

with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    store_path = root / "sessions.json"
    store = SessionStore(store_path)
    store.add(start=datetime(2026, 11, 28, 9, 0),
              minutes=25, label="写作")
    assert SessionStore(store_path).stats()["total"]["minutes"] == 25.0

    env = {**os.environ, "PYTHONIOENCODING": "cp1252:strict", "PYTHONUTF8": "0"}
    env.pop("PYTHONPATH", None)
    result = subprocess.run(
        [sys.executable, "-m", "pomo", "--help"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert "番茄钟" in result.stdout.decode("utf-8")

    result = subprocess.run(
        [sys.executable, "-m", "pomo", "stats", "--store", str(store_path),
         "--json"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    data = json.loads(result.stdout.decode("utf-8"))
    assert data["total"]["count"] == 1
    assert "写作" in result.stdout.decode("utf-8")

    script = Path(sysconfig.get_path("scripts")) / (
        "pomo.exe" if os.name == "nt" else "pomo")
    assert script.is_file(), script
    result = subprocess.run(
        [str(script), "stats", "--store", str(store_path), "--json"],
        cwd=tmp, capture_output=True, env=env,
    )
    assert result.returncode == 0, result.stderr.decode("utf-8")
    assert json.loads(result.stdout.decode("utf-8"))["total"]["count"] == 1

print("pomo 1.0.1 installed wheel smoke test passed")
