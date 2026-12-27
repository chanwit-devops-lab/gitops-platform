# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml==6.0.3"]
# ///
"""Render every tool of every cluster into .rendered/, so CI can check it."""
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / ".rendered"
KUBE_VERSION = "1.35.8"


def render(entry):
    cluster, tool = entry.parent.name, yaml.safe_load(entry.read_text())
    if tool["name"] != entry.stem:
        return f"{entry.relative_to(ROOT)}: name must be {entry.stem}"
    values = ROOT / "platform" / tool["name"]
    cmd = ["helm", "template", tool["name"], tool["chart"], "--repo", tool["repoURL"],
           "--version", tool["version"], "--namespace", tool["namespace"],
           "--kube-version", KUBE_VERSION, "--include-crds", "--skip-tests"]
    for f in (values / "values.yaml", values / f"values-{cluster}.yaml"):
        if f.exists():
            cmd += ["--values", str(f)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode:
        return f"{entry.relative_to(ROOT)}: helm failed\n{result.stderr}"
    (OUT / cluster / f"{tool['name']}.yaml").write_text(result.stdout)
    return None


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    entries = sorted(ROOT.glob("clusters/*/*.yaml"))
    for entry in entries:
        (OUT / entry.parent.name).mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        errors = [e for e in pool.map(render, entries) if e]
    if errors:
        sys.exit("\n".join(errors))
    for f in sorted(ROOT.glob("bootstrap/*/*.yaml")):
        (OUT / f"bootstrap-{f.parent.name}-{f.name}").write_text(f.read_text())
    print(f"rendered {len(entries)} tools")


main()
