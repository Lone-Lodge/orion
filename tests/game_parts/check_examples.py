"""Run the marked README examples one at a time."""
from pathlib import Path
import re
import subprocess
import sys

root = Path(__file__).resolve().parents[2]
here = Path(__file__).resolve().parent
out = here / "build" / "readme"
out.mkdir(parents=True, exist_ok=True)
names = ("inventory", "quest", "dialogue", "steer", "ability", "ui", "widgets", "language")
failed = False
for name in names:
    readme = (root / "orbs" / name / "README.md").read_text(encoding="utf-8")
    match = re.search(r"<!-- game-parts-example -->\s*```orion\n(.*?)\n```", readme, re.S)
    if not match:
        raise SystemExit(f"missing example: {name}")
    file = out / f"doc_{name}.or"
    file.write_text(match.group(1) + "\n", encoding="utf-8")
    result = subprocess.run([str(root / "dist" / "orbit.exe"), "run", str(file)],
                            cwd=here / "fixtures", capture_output=True, text=True, timeout=90)
    print(f"{name}: exit {result.returncode}", flush=True)
    if result.returncode:
        print(result.stdout, result.stderr, flush=True)
        failed = True
sys.exit(int(failed))
