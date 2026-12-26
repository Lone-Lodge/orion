"""health_ci.py - what a CI run measured, as rows for the file health.or writes.

    python3 tools/health_ci.py <run id> runs.csv

The run builds and measures on Linux, Windows and macOS, so this is the only
picture of the last two that needs no such machine. Reads the logs with `gh`.
The Linux runner's rows say `linux-ci`: it is not the machine health.or runs on,
and its times belong beside the other two, not in that machine's history.
"""
import csv
import json
import re
import subprocess
import sys

REPO = "repos/{owner}/{repo}/actions"
SYSTEMS = {"ubuntu-latest": "linux-ci", "windows-latest": "windows", "macos-latest": "macos"}
PHASES = ["lex", "parse", "ir", "emit"]


def api(path):
    return subprocess.run(["gh", "api", path], capture_output=True, check=True).stdout.decode("utf-8", "replace")


def rows_of(log):
    """(group, name, status, value, unit, baseline, note) for each thing the log measured."""
    operations = {}
    for line in log.splitlines():
        line = re.sub(r"\x1b\[[0-9;]*m", "", re.sub(r"^\ufeff?\S+Z ", "", line)).rstrip()
        if m := re.match(r"  (ok|FAIL) +(\w+) +(\d+)s *(.*)", line):
            status = "fail" if m[1] == "FAIL" else "skip" if m[4] else "ok"
            yield "gate", m[2], status, m[3], "s", "", m[4]
        elif m := re.match(r"Pass: (\d+) / (\d+)", line):
            yield "smoke", "smoke tests", "", m[1], "tests", "", m[2]
        elif m := re.match(r"  (\w+) +\d+ +(\d+) +(\d+) +(\d+) +(\d+) +\d+ +(\d+)$", line):
            if m[6] != "0":  # what a machine without a way to read its memory says
                yield "memory", m[1], "", m[6], "MB", "", ""
            if m[1] == "bundle":
                for phase, value in zip(PHASES, m.groups()[1:5]):
                    yield "phase", phase, "", value, "ms", "", ""
        elif m := re.match(r"  (\w+) +\d+ +(\d+) +\d+$", line):
            operations[m[1]] = m[2]
        elif m := re.match(r"  (\w+) +(\d+) ms vs +(\d+) ms baseline", line):
            # Both benches name a case `interp`; only the second has counted operations.
            group = "runtime" if operations else "compile"
            yield group, m[1], "", m[2], "ms", m[3], operations.get(m[1], "")


def main():
    run, path = sys.argv[1:3]
    commit = json.loads(api(f"{REPO}/runs/{run}"))["head_sha"][:7]
    with open(path, "a", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\n")
        for job in json.loads(api(f"{REPO}/runs/{run}/jobs?per_page=100"))["jobs"]:
            # Each system's gates are shared out: `linux / ubuntu-latest 2/4`.
            system = next((name for name in SYSTEMS if re.search(rf"{name} \d+/\d+$", job["name"])), None)
            if not system:
                continue
            found = list(rows_of(api(f"{REPO}/jobs/{job['id']}/logs")))
            for row in found:
                writer.writerow([job["started_at"], commit, SYSTEMS[system], *row])
            print(f"{job['name']}: {len(found)} rows")


main()
