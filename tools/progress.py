#!/usr/bin/env python3
"""progress.py - how `dev` and the open pull requests are doing, as JSON.

Read by `.github/workflows/progress.yml`, which keeps it in the branch `progress` for a card in a chat to show.
Needs `gh` and GITHUB_REPOSITORY, as on a runner. `--test` asks nothing of GitHub.
"""
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

RED = {"failure", "timed_out", "startup_failure"}


def ask(path):
    said = subprocess.run(["gh", "api", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}"], capture_output=True, text=True)
    if said.returncode:
        sys.exit(f"progress.py: GitHub did not answer {path}: {said.stderr.strip()}")
    return json.loads(said.stdout)


def plain(title):
    return re.sub(r"^!(Add|Update|Del)\s+(CL-\d+\s+)?", "", title.split("\n")[0])


def system(jobs, name):
    """One system's shares of a whole run."""
    shares = [j for j in jobs if j["name"].startswith(name + " /")]
    return {
        "all": len(shares),
        "done": sum(j["status"] == "completed" for j in shares),
        "red": sum(j["conclusion"] in RED for j in shares),
        "green": sum(j["conclusion"] == "success" for j in shares),
    }


def standing(checks):
    """held, red, going or green. While dev is red the two system jobs fall unrun, so they say nothing of the change."""
    red = {c["name"] for c in checks if c["conclusion"] in RED}
    if "dev is green" in red:
        return "held"
    if red:
        return "red"
    green = {c["name"] for c in checks if c["conclusion"] == "success"}
    if any(c["status"] != "completed" for c in checks) or not {"ubuntu-latest", "windows-latest"} <= green:
        return "going"
    return "green"


def progress():
    now = datetime.now(timezone.utc)
    runs = ask("actions/workflows/green.yml/runs?branch=dev&event=push&per_page=1")["workflow_runs"]
    dev = None
    if runs:
        jobs = ask(f"actions/runs/{runs[0]['id']}/jobs?per_page=100")["jobs"]
        dev = {"url": runs[0]["html_url"], "started": runs[0]["run_started_at"], "going": runs[0]["status"] != "completed",
               "linux": system(jobs, "linux"), "windows": system(jobs, "windows")}
    # Older ones lie still, and would hide those that move.
    pulls = [p for p in ask("pulls?state=open&base=dev&per_page=60")
             if now - datetime.fromisoformat(p["created_at"].replace("Z", "+00:00")) < timedelta(days=4)]
    with ThreadPoolExecutor(8) as pool:
        said = list(pool.map(lambda p: standing(ask(f"commits/{p['head']['sha']}/check-runs?per_page=100")["check_runs"]), pulls))
    return {
        "read": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dev": dev,
        "pulls": [{"number": p["number"], "title": plain(p["title"]), "is": s} for p, s in zip(pulls, said)],
        "in": [{"url": c["html_url"], "title": plain(c["commit"]["message"]), "at": c["commit"]["committer"]["date"]}
               for c in ask("commits?sha=dev&per_page=3")],
    }


def test():
    def check(name, conclusion, status="completed"):
        return {"name": name, "conclusion": conclusion, "status": status}
    both = [check("ubuntu-latest", "success"), check("windows-latest", "success")]
    fell = [check("ubuntu-latest", "failure"), check("windows-latest", "failure")]
    assert standing(both) == "green"
    assert standing(fell) == "red"
    assert standing(fell + [check("dev is green", "failure")]) == "held"
    assert standing(both + [check("words", None, "queued")]) == "going"
    assert standing([]) == "going"
    assert plain("!Update CL-494 Fix black menu\n\n- a") == "Fix black menu"
    assert plain("!Add Fire") == "Fire"
    jobs = [check("linux / ubuntu-latest 1/2", "success"), check("linux / ubuntu-latest 2/2", None, "in_progress"), check("windows / windows-latest 1/1", "failure")]
    assert system(jobs, "linux") == {"all": 2, "done": 1, "red": 0, "green": 1}
    assert system(jobs, "windows")["red"] == 1


if __name__ == "__main__":
    if "--test" in sys.argv:
        test()
        print("progress: ok")
    else:
        print(json.dumps(progress(), ensure_ascii=False))
