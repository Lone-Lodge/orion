"""Kill a real save during its .new write and verify the previous save remains whole."""
import os
from pathlib import Path
import tempfile
from runner import EXE, limited_run

with tempfile.TemporaryDirectory(prefix="orion-save-atomic-") as tmp:
    root = Path(tmp)
    os.environ["ORION_SAVES"] = str(root / "saves")
    (root / "mode.txt").write_text("atomic-old", encoding="ascii")
    old = limited_run(EXE, root, 5)
    assert old.returncode == 0 and b"SAVED" in old.stdout, (old.stdout, old.stderr)
    slot = root / "saves" / "Probe" / "slot.save"
    pending = slot.with_suffix(".new")
    original = slot.read_bytes()
    with (root / "large.bin").open("wb") as f:
        for _ in range(512): f.write(b"x" * 65536)
    (root / "mode.txt").write_text("atomic-new", encoding="ascii")
    for attempt in range(5):
        if pending.exists(): pending.unlink()
        result = limited_run(EXE, root, 10, watch=pending)
        if result.returncode == 99: break
    else:
        raise AssertionError("Could not observe the temporary save while writing")
    assert slot.read_bytes() == original, "previous save changed during interrupted write"
    print(f"interrupted save: old {len(original)} bytes intact; attempt {attempt + 1}")
