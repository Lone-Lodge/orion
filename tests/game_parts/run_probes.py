"""Run the windowless game-part probes sequentially."""
from pathlib import Path
import subprocess
import sys

here = Path(__file__).resolve().parent
orbit = here.parents[1] / "dist" / "orbit.exe"
names = ("bag", "quest", "talk", "keys", "ability", "menu", "words", "widgets", "combined")
failed = False
for name in names:
    source = "src/combined.or" if name == "combined" else f"src/probe_{name}.or"
    try:
        result = subprocess.run([str(orbit), "run", source], cwd=here,
                                capture_output=True, encoding="utf-8", errors="replace", timeout=90)
        print(f"{name}: exit {result.returncode}", flush=True)
        if result.returncode:
            print(result.stdout, result.stderr, flush=True)
            failed = True
    except subprocess.TimeoutExpired:
        print(f"{name}: timed out", flush=True)
        failed = True
sys.exit(int(failed))
