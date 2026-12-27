"""Run all seven reader checks with a shared 19 second deadline."""
import time
from runner import run, SEED
start = time.monotonic()
count = failures = 0
for kind in ("save", "scene", "config", "rules", "assets", "json", "png"):
    if time.monotonic() - start > 18:
        print("gate deadline exceeded")
        failures += 1
        break
    n, f = run(kind, SEED, deadline=start + 19)
    count += n
    failures += f
print(f"total: {count} inputs, {failures} failures, {time.monotonic()-start:.2f}s")
raise SystemExit(bool(failures))
