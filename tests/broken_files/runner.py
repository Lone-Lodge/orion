"""Deterministic, bounded reader probes. Run each format in a separate process."""
import argparse
import ast
import math
import ctypes
import json
import os
from pathlib import Path
import random
import re
import struct
import subprocess
import tempfile
import time
import zlib

ROOT = Path(__file__).resolve().parent
EXE = ROOT / "build" / "broken_files_cli.exe"
SEED = 73129
MEMORY = 512 * 1024 * 1024
TIMEOUT = 1.0

def limited_run(exe, cwd, timeout, watch=None):
    if os.name != "nt":
        import resource
        def limits():
            resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))
        p = subprocess.Popen([str(exe)], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             preexec_fn=limits)
        return finish_process(p, timeout, watch)
    # A Job Object limits committed memory and kills the child if the job closes.
    from ctypes import wintypes as w
    class Basic(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64), ("PerJobUserTimeLimit", ctypes.c_int64),
                    ("LimitFlags", w.DWORD), ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t), ("ActiveProcessLimit", w.DWORD),
                    ("Affinity", ctypes.c_size_t), ("PriorityClass", w.DWORD), ("SchedulingClass", w.DWORD)]
    class IO(ctypes.Structure):
        _fields_ = [(x, ctypes.c_uint64) for x in ("ReadOperationCount", "WriteOperationCount",
                    "OtherOperationCount", "ReadTransferCount", "WriteTransferCount", "OtherTransferCount")]
    class Extended(ctypes.Structure):
        _fields_ = [("BasicLimitInformation", Basic), ("IoInfo", IO), ("ProcessMemoryLimit", ctypes.c_size_t),
                    ("JobMemoryLimit", ctypes.c_size_t), ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]
    k = ctypes.WinDLL("kernel32", use_last_error=True)
    k.CreateJobObjectW.restype = w.HANDLE
    k.CreateJobObjectW.argtypes = [ctypes.c_void_p, w.LPCWSTR]
    k.SetInformationJobObject.argtypes = [w.HANDLE, ctypes.c_int, ctypes.c_void_p, w.DWORD]
    k.AssignProcessToJobObject.argtypes = [w.HANDLE, w.HANDLE]
    k.CloseHandle.argtypes = [w.HANDLE]
    job = k.CreateJobObjectW(None, None)
    if not job: raise ctypes.WinError(ctypes.get_last_error())
    p = None
    try:
        info = Extended()
        info.BasicLimitInformation.LimitFlags = 0x100 | 0x2000
        info.ProcessMemoryLimit = MEMORY
        if not k.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        p = subprocess.Popen([str(exe)], cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if not k.AssignProcessToJobObject(job, int(p._handle)):
            raise ctypes.WinError(ctypes.get_last_error())
        return finish_process(p, timeout, watch)
    finally:
        if p and p.poll() is None:
            p.kill()
            p.wait()
        k.CloseHandle(job)

def finish_process(p, timeout, watch):
    try:
        if watch:
            end = time.monotonic() + timeout
            while p.poll() is None and time.monotonic() < end:
                if watch.exists():
                    p.kill()
                    out, err = p.communicate()
                    return subprocess.CompletedProcess(p.args, 99, out, err)
                time.sleep(.0005)
            if p.poll() is None:
                raise subprocess.TimeoutExpired(p.args, timeout)
        out, err = p.communicate(timeout=timeout)
        return subprocess.CompletedProcess(p.args, p.returncode, out, err)
    finally:
        if p.poll() is None:
            p.kill()
            p.wait()


def cases(kind, seed, root):
    rng = random.Random(seed)
    if kind == "save": base = (root / "save-seed.bin").read_bytes()
    elif kind == "png": base = (root / "png-seed.bin").read_bytes()
    else: base = FIXTURES[kind]
    yield "valid", base, "valid"
    if kind not in ("save", "png"):
        yield "crlf", base.replace(b"\n", b"\r\n"), "valid"
    yield "empty", b"", "valid" if kind == "scene" else "invalid"
    # All truncations end inside a required token or the final closing delimiter.
    for i in range(4):
        pos = rng.randrange(1, max(2, len(base) - 1)) if kind in ("save", "png", "json", "assets") else len(base) - 2
        yield f"cut-{i}", base[:pos], "invalid"
    for i in range(16):
        pos = rng.randrange(len(base))
        data = bytearray(base)
        data[pos] ^= 1 << rng.randrange(8)
        yield f"flip-{i}", bytes(data), "oracle" if kind in ("json", "assets") else "invalid" if kind in ("save", "png") else "observe"
    if kind in ("save", "png"):
        yield "new-version", (base.replace(b"orion save 1", b"orion save 2", 1) if kind == "save"
                              else base[:8] + b"\xff\xff\xff\xff" + base[12:]), "invalid"
        for i in range(3):
            data = bytearray(base)
            pos = rng.randrange(len(data))
            data[pos] ^= 128
            yield f"byte-{i}", bytes(data), "invalid"
        if kind == "png":
            def chunk(name, body):
                return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))
            def header(depth=8, colour=2, compression=0, filt=0):
                return chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, depth, colour, compression, filt, 0))
            sig = base[:8]
            data = chunk(b"IDAT", zlib.compress(bytes([0, 255, 0, 0])))
            end = chunk(b"IEND", b"")
            yield "valid-transparent-rgb", sig + header() + chunk(b"tRNS", bytes([0, 255, 0, 0, 0, 0])) + data + end, "transparent"
            width, height = 32, 32
            colors = [tuple(rng.choice((0, 0, 0, 32, 64, 128, 255)) for _ in range(3))
                      for _ in range(width * height)]
            raw = b"".join(b"\0" + bytes(v for rgb in colors[y*width:(y+1)*width] for v in rgb)
                           for y in range(height))
            ihdr = chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
            image = sig + ihdr + chunk(b"IDAT", zlib.compress(raw)) + end
            pixels = [r | g << 8 | b << 16 | 255 << 24 for r, g, b in colors]
            yield "valid-zlib-rgb", image, ("pixels", width, height, pixels)
            for name, image in [
                ("bad-depth", sig + header(1) + data + end),
                ("bad-compression", sig + header(compression=1) + data + end),
                ("bad-filter", sig + header() + chunk(b"IDAT", zlib.compress(bytes([5, 255, 0, 0]))) + end),
                ("bad-adler", sig + header() + chunk(b"IDAT", zlib.compress(bytes([0, 255, 0, 0]))[:-1] + b"\x01") + end),
                ("new-critical", sig + header() + chunk(b"NEWV", b"") + data + end),
            ]: yield name, image, "invalid"
        if kind == "save":
            n = base.find(b"\n", len(b"orion save 1\n"))
            yield "header-separator", base[:n] + b" " + base[n+1:], "invalid"
        return
    if kind in ("json", "assets"):
        for i, bad in enumerate([b'{"x":true,}', b'{"x":01}', b'{"x":"\\q"}',
                                  b'{"x":"\\u00xz"}', b'{"x":"\xff"}',
                                  b'{"x":' + b"[" * 220 + b"0" + b"]" * 220 + b"}",
                                  b'{"x":' + b"9" * 1000 + b"}",
                                  b'{"x":null}junk', b'{"version":999}']):
            yield f"special-{i}", bad, "invalid" if i != 8 else "oracle"
        yield "exponent", b'{"x":1e3}', "oracle"
        yield "overflow-exponent", b'{"x":1e999}', "invalid"
    else:
        if kind == "config":
            changes = [base.replace(b"7", b"true"), base.replace(b"7", b"9"*1000),
                       base.replace(b'"Ada"', b"7"), base + b"extra = 1\n",
                       base.replace(b"label", b"a"*4096), base.replace(b"x =", b"x." + b"a."*100 + b"a =")]
        elif kind == "scene":
            changes = [base.replace(b"7", b"true"), base + b"    extra = 1\n",
                       base.replace(b"a:", b"a"*4096 + b":"), base.replace(b"7", b"9"*1000),
                       base.replace(b"at =", b"at = [" + b"["*220)]
        else:
            changes = [base.replace(b"high = 3", b"high = 0"), base.replace(b"wide = 1", b"wide = true"),
                       base + b"extra = 1\n", base.replace(b'"wall"', b'"' + b"a"*4096 + b'"'),
                       base.replace(b"high = 3", b"high = " + b"9"*1000)]
        for i, bad in enumerate(changes):
            yield f"field-{i}", bad, "observe"
        lines = base.splitlines(keepends=True)
        for i in range(min(3, len(lines))):
            yield f"remove-{i}", b"".join(lines[:i] + lines[i+1:]), "invalid" if kind == "scene" and len(lines) == 1 else "observe"
            yield f"double-{i}", b"".join(lines[:i] + [lines[i]] + lines[i:]), "observe"
        for i, bad in enumerate([b'unknown = true\n', b'x = [\n', b'x = ' + b"[" * 220,
                                 b"x = " + b"9" * 1000 + b"\n",
                                 b"a" * 4096 + b" = 1\n", b'\xff\xfe\x00',
                                 b'version = 999\n', b'x = "wrong"\n']):
            yield f"special-{i}", bad, "invalid"

def text_model(kind, data):
    """Independent model of the small, deliberately restricted fixture grammar."""
    try:
        src = data.decode("utf-8")
        if "\x00" in src: return None
        lines = [line for line in src.splitlines() if line.strip() and not line.lstrip().startswith("#")]
        def value(raw):
            raw = re.sub(r"\btrue\b", "True", raw)
            raw = re.sub(r"\bfalse\b", "False", raw)
            return ast.literal_eval(raw)
        fields = {}
        if kind == "scene":
            if not lines: return {}
            if len(lines) != 2: return None
            m = re.fullmatch(r"thing ([A-Za-z_][A-Za-z_0-9]*):", lines[0])
            n = re.fullmatch(r" +at\s*=\s*(-?\d+)", lines[1])
            if not m or not n: return None
            at = int(n[1])
            return {m[1]: at} if -(2**63) <= at < 2**63 else None
        for line in lines:
            m = re.fullmatch(r"([A-Za-z_][A-Za-z_0-9]*)\s*=\s*(.+)", line)
            if not m or m[1] in fields: return None
            fields[m[1]] = value(m[2])
        if kind == "config":
            if set(fields) != {"x", "label"} or type(fields["x"]) is not int or type(fields["label"]) is not str:
                return None
            if not -(2**63) <= fields["x"] < 2**63: return None
        else:
            if set(fields) != {"id", "kind", "points", "high", "wide", "stiff", "lift", "seed", "style", "fittings"}: return None
            if type(fields["id"]) is not int or type(fields["seed"]) is not int or type(fields["kind"]) is not str or type(fields["stiff"]) is not bool:
                return None
            if type(fields["points"]) is not list or len(fields["points"]) < 2: return None
            if not all(type(p) is tuple and len(p) == 3 and all(type(v) in (int, float) and math.isfinite(v) for v in p)
                       for p in fields["points"]): return None
            if not all(type(fields[k]) in (int, float) and math.isfinite(fields[k]) and fields[k] > 0
                       for k in ("high", "wide")): return None
            if type(fields["lift"]) not in (int, float) or not math.isfinite(fields["lift"]): return None
            if type(fields["style"]) is not dict or fields["fittings"] != []: return None
        return fields
    except (ValueError, SyntaxError, UnicodeError, OverflowError, TypeError):
        return None


def json_oracle(data):
    def pairs(items):
        return dict(items)
    def reject(s): raise ValueError(s)
    try:
        value = json.loads(data.decode("utf-8"), object_pairs_hook=pairs, parse_constant=reject)
        def depth(v, n=0):
            if n > 200: raise ValueError("depth")
            if isinstance(v, dict):
                for x in v.values(): depth(x, n+1)
            if isinstance(v, list):
                for x in v: depth(x, n+1)
        depth(value)
        return True, value
    except (ValueError, UnicodeError, RecursionError):
        return False, None

def run(kind, seed=SEED, deadline=None):
    started = time.monotonic()
    count = failures = 0
    with tempfile.TemporaryDirectory(prefix="orion-broken-") as tmp:
        work = Path(tmp)
        (work / "mode.txt").write_text("init", encoding="ascii")
        init = limited_run(EXE, work, min(5, max(.01, deadline - time.monotonic())) if deadline else 5)
        if init.returncode or not (work / "save-seed.bin").exists():
            raise RuntimeError(f"probe initialization failed: {init.stderr!r}")
        (work / "mode.txt").write_text(kind, encoding="ascii")
        baseline = None
        for label, data, expected in cases(kind, seed, work):
            if deadline and time.monotonic() >= deadline:
                print(f"{kind}: time budget exceeded")
                return count, failures + 1
            count += 1
            (work / "input.bin").write_bytes(data)
            try:
                p = limited_run(EXE, work, min(TIMEOUT, max(.01, deadline - time.monotonic())) if deadline else TIMEOUT)
                out = p.stdout.decode("utf-8", "replace").rstrip("\r\n")
                ok = p.returncode == 0 and (out.startswith("ACCEPT ") or out.startswith("ERROR "))
                accepted = out.startswith("ACCEPT ")
                if label == "valid":
                    baseline = out
                    if kind in ("json", "assets"):
                        good, value = json_oracle(data)
                        try: ok = ok and good and json.loads(out[7:]) == value
                        except ValueError: ok = False
                    if kind == "png": ok = ok and out == "ACCEPT 1x1 [4278190335]"
                    if kind == "save": ok = ok and 'day = 7' in out and 'name = "Ada"' in out
                if expected == "valid": ok = ok and accepted and (out == baseline if label in ("valid", "crlf") else True)
                elif expected == "invalid": ok = ok and not accepted
                elif expected == "transparent": ok = ok and accepted and out == "ACCEPT 1x1 [255]"
                elif isinstance(expected, tuple) and expected[0] == "pixels":
                    try:
                        dimensions, pixels = out[7:].split(" ", 1)
                        ok = ok and accepted and dimensions == f"{expected[1]}x{expected[2]}" and ast.literal_eval(pixels) == expected[3]
                    except (ValueError, SyntaxError): ok = False
                elif kind in ("json", "assets"):
                    good, value = json_oracle(data)
                    ok = ok and accepted == good
                    if good and accepted:
                        try: ok = ok and json.loads(out[7:]) == value
                        except ValueError: ok = False
                if kind in ("config", "scene", "rules"):
                    model = text_model(kind, data)
                    ok = ok and accepted == (model is not None)
                    if accepted:
                        ok = ok and text_model(kind, out[7:].encode("utf-8")) == model
                    else:
                        ok = ok and bool(re.search(r"line [0-9]+:[0-9]+|at line [0-9]+", out))
                if not ok:
                    failures += 1
                    print(f"{kind}/{label}: exit={p.returncode} output={out[:180]!r} stderr={p.stderr[:100]!r}")
            except subprocess.TimeoutExpired:
                failures += 1
                print(f"{kind}/{label}: timeout")
    print(f"{kind}: {count} inputs, {failures} failures")
    return count, failures

FIXTURES = {
    "json": b'{"name":"Ada","day":7,"flags":[true,false]}',
    "assets": b'{"name":"Ada","day":7,"flags":[true,false]}',
    "config": b'x = 7\nlabel = "Ada"\n',
    "scene": b'thing a:\n    at = 7\n',
    "rules": b'id = 7\nkind = "wall"\npoints = [(0, 0, 0), (1, 0, 0)]\nhigh = 3\nwide = 1\nstiff = false\nlift = 0\nseed = 7\nstyle = {}\nfittings = []\n',
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("format", choices=sorted((*FIXTURES, "save", "png")))
    ap.add_argument("--seed", type=int, default=SEED)
    args = ap.parse_args()
    _, failures = run(args.format, args.seed)
    raise SystemExit(bool(failures))
