"""Run the documented local context-pack workflow through the CLI."""

import json
import os
import subprocess
import sys
from pathlib import Path


def test_local_context_pack_walkthrough_builds_lists_and_shows_same_pack(tmp_path):
    root = Path(__file__).resolve().parents[1]
    document = (root / "docs/context-packs.md").read_text()
    walkthrough = document.split("## Local walkthrough\n", 1)[1]
    script = walkthrough.split("```bash\n", 1)[1].split("```", 1)[0]
    home = tmp_path / "home"
    home.mkdir()
    env = {
        **os.environ,
        "HOME": str(home),
        "TMPDIR": str(tmp_path),
        "XDG_CONFIG_HOME": str(home / "config"),
        "XDG_CACHE_HOME": str(home / "cache"),
        "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ.get("PATH", ""),
    }
    result = subprocess.run(
        ["bash", "-eu", "-c", script],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    decoder = json.JSONDecoder()
    output = result.stdout.strip()
    payloads = []
    while output:
        payload, end = decoder.raw_decode(output)
        payloads.append(payload)
        output = output[end:].lstrip()
    assert len(payloads) == 4
    _, built, listed, shown = payloads
    assert listed["pack_count"] == 1
    assert listed["packs"][0]["pack_id"] == built["pack_id"]
    assert shown["pack"]["pack_id"] == built["pack_id"]
    assert Path(built["path"]).is_relative_to(tmp_path)
