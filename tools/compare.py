"""compare.py - the same small programs in Orion and in other languages.

    python3 tools/compare.py                       # all, add to dist/compare.csv
    python3 tools/compare.py runs.csv              # add to another file
    python3 tools/compare.py runs.csv tables       # only these programs

tests/bench/compare/<program>.<language> are written the plain way in each
language, not tuned. A language whose tool is missing is left out, and so is one
with no file for a program (C has no table). An answer that differs from the
others is an error: a fast wrong answer is no result. Time is the best of three
runs, memory the most any of them held, and code the words, numbers and signs in
the source, so that how the lines are broken does not matter. Build is after a
change to the source, and rebuild with nothing changed, where some tools answer
from a cache. Needs Linux or macOS, and dist/orbit.exe.
"""
import csv
import os
import re
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOURCES = os.path.join(ROOT, "tests/bench/compare")
WORK = os.path.join(ROOT, "dist/.compare")
FIELDS = ["at", "commit", "os", "group", "name", "status", "value", "unit", "baseline", "note"]

# language: (extension, tool, build command or None, run command)
LANGUAGES = {
    "Orion": ("or", os.path.join(ROOT, "dist/orbit.exe"), ["{tool}", "build", "main.or"], ["./main"]),
    "C": ("c", "clang", ["{tool}", "-O2", "main.c", "-o", "main"], ["./main"]),
    "Rust": ("rs", "rustc", ["{tool}", "-O", "main.rs", "-o", "main"], ["./main"]),
    "Go": ("go", "go", ["{tool}", "build", "-o", "main", "main.go"], ["./main"]),
    "Java": ("java", "javac", ["{tool}", "main.java"], ["java", "Main"]),
    "JavaScript": ("js", "node", None, ["node", "main.js"]),
    "Python": ("py", "python3", None, ["python3", "main.py"]),
}


# The size each program works on. Timing a build puts a new one there, so that the
# program is another one, which no cache holds. A comment or a function nobody
# calls would not do: a tool may see that the result is the same.
SIZES = {
    "calls": 40, "garbage": 10000000, "lists": 20000000, "reals": 800, "tables": 3000000, "nbody": 3000000, "trees": 60, "sorting": 2000000, "words": 400000, "grid": 50,
    "matrix": 400, "intkeys": 3000000, "closures": 1000000}


# A child starts out with the memory of whoever started it, and Python's 14 MB
# would hide what a small program holds. So this starts it: "<seconds> <peak>".
STARTER = """
#include <stdio.h>
#include <sys/resource.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>
int main(int n, char **args) {
    struct timespec a, b;
    struct rusage used;
    int status;
    clock_gettime(CLOCK_MONOTONIC, &a);
    pid_t child = fork();
    if (!child) { execvp(args[1], args + 1); _exit(127); }
    wait4(child, &status, 0, &used);
    clock_gettime(CLOCK_MONOTONIC, &b);
    fprintf(stderr, "\\n%f %ld\\n", (b.tv_sec - a.tv_sec) + (b.tv_nsec - a.tv_nsec) / 1e9, used.ru_maxrss);
    return status != 0;
}
"""


def run(command, folder):
    """(answer, seconds, peak MB) of one run."""
    done = subprocess.run([os.path.join(WORK, "starter"), *command], cwd=folder, capture_output=True, text=True)
    if done.returncode:
        raise SystemExit(f"{command} in {folder} failed: {done.stderr}")
    seconds, held = done.stderr.split()[-2:]
    return done.stdout.strip(), float(seconds), int(held) / (1024 * 1024 if sys.platform == "darwin" else 1024)


def parts(source):
    """How many words, numbers and signs a program takes to write."""
    with open(source, encoding="utf-8") as text:
        return len(re.findall(r"\d[\w.]*|\w+|[-+*/%<>=!&|?:]+|[^\w\s]", text.read()))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist/compare.csv")
    programs = sys.argv[2:] or sorted({name.split(".")[0] for name in os.listdir(SOURCES)})
    commit = subprocess.check_output(["git", "describe", "--always", "--dirty"], cwd=ROOT, text=True).strip()
    prefix = [time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), commit, {"darwin": "macos"}.get(sys.platform, sys.platform)]
    os.makedirs(WORK, exist_ok=True)
    subprocess.run(["clang", "-O2", "-x", "c", "-", "-o", os.path.join(WORK, "starter")], input=STARTER, text=True, check=True)
    rows = []
    for program in programs:
        answers = {}
        for language, (extension, tool, build, command) in LANGUAGES.items():
            source = os.path.join(SOURCES, f"{program}.{extension}")
            if not os.path.exists(source) or not shutil.which(tool):
                continue
            folder = os.path.join(WORK, program, language)
            shutil.rmtree(folder, ignore_errors=True)
            os.makedirs(folder)
            shutil.copy(source, os.path.join(folder, f"main.{extension}"))
            rows.append(["code", program, language, parts(source), "parts"])
            if build:
                copied = os.path.join(folder, f"main.{extension}")
                plain = open(copied, encoding="utf-8").read()
                builds = {"build": [], "rebuild": []}
                for _ in range(3):
                    with open(copied, "w", encoding="utf-8") as changed:
                        changed.write(re.sub(rf"(?<!\d){SIZES[program]}(?!\d)", str(time.time_ns() // 1000 % 10**9), plain))
                    for kind in builds:
                        started = time.perf_counter()
                        subprocess.run([part.format(tool=tool) for part in build], cwd=folder, check=True, capture_output=True)
                        builds[kind].append(time.perf_counter() - started)
                shutil.copy(source, copied)
                subprocess.run([part.format(tool=tool) for part in build], cwd=folder, check=True, capture_output=True)
                for kind, times in builds.items():
                    rows.append([kind, program, language, round(min(times), 3), "s"])
            runs = [run(command, folder) for _ in range(3)]
            answers[language] = runs[0][0]
            took, held = min(r[1] for r in runs), max(r[2] for r in runs)
            rows.append(["time", program, language, round(took, 3), "s"])
            rows.append(["peak", program, language, round(held, 1), "MB"])
            print(f"{program:8} {language:11} {took:7.2f} s {held:7.0f} MB", flush=True)
        if len(set(answers.values())) > 1:
            raise SystemExit(f"{program}: the answers differ: {answers}")
    new = not os.path.exists(path)
    with open(path, "a", newline="") as out:
        writer = csv.writer(out, quoting=csv.QUOTE_ALL, lineterminator="\n")
        if new:
            out.write(",".join(FIELDS) + "\n")
        for kind, program, language, value, unit in rows:
            writer.writerow(prefix + [f"compare_{kind}", program, "", value, unit, "", language])
    print(f"wrote {path}")


main()
