"""Run the assets reader mutations."""
import sys
from runner import run, SEED
if __name__ == "__main__":
    seed = int(sys.argv[1]) if len(sys.argv) > 1 else SEED
    _, failures = run("assets", seed)
    raise SystemExit(bool(failures))
