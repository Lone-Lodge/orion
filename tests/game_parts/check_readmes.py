"""Run each windowless README program in isolation, one at a time."""
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
with tempfile.TemporaryDirectory() as work:
    for name in ("inventory", "quest", "dialogue", "steer", "ability", "ui", "language"):
        readme = (root / "orbs" / name / "README.md").read_text(encoding="utf-8")
        section = readme.split("## Try it without a window\n", 1)[1]
        program = section.split("```orion\n", 1)[1].split("\n```", 1)[0]
        print(f"Checking {name}", flush=True)
        Path(work, "check.or").write_text(program + "\n", encoding="utf-8")
        subprocess.run([root / "dist" / "orbit.exe", "run", "check.or"], cwd=work, check=True)

    readers = {"inventory": "read_goods", "quest": "read_quests",
               "dialogue": "read_talks", "ability": "read_book"}
    code = [f"use {name}" for name in readers]
    code.append("define main() -> number:")
    for name, reader in readers.items():
        readme = (root / "orbs" / name / "README.md").read_text(encoding="utf-8")
        data = readme.split("## In a game\n", 1)[1].split("```\n", 1)[1].split("\n```", 1)[0]
        Path(work, name + ".txt").write_text(data + "\n", encoding="utf-8")
        code.extend([f'    choose {reader}(embed "{name}.txt"):',
                     '        error(why) then:', '            print_line(why)',
                     '            return 1', '        ok(_book) then 0'])
    code.append("    0")
    Path(work, "books.or").write_text("\n".join(code) + "\n", encoding="utf-8")
    print("Checking the four rule files", flush=True)
    subprocess.run([root / "dist" / "orbit.exe", "run", "books.or"], cwd=work, check=True)
