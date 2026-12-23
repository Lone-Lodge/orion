# Random list programs, each run against a Python model that deep-copies.
#   python tests/open/fuzz.py 0 20      seeds 0..19, six cases each
import os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import gen

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
WORK = os.path.join(ROOT, 'dist', '.fuzz_values')
LIBS = ['-lws2_32'] if os.name == 'nt' else ['-lm', '-lpthread']

def answer(src):
    base = os.path.splitext(src)[0]
    for cmd in ([os.path.join(ROOT, 'dist', 'orion.exe'), src, base + '.ll', os.path.join(ROOT, 'orbs')],
                ['clang', '-O1', '-w', base + '.ll', os.path.join(ROOT, 'runtime', 'orion_rt.c'), *LIBS, '-o', base + '.exe'],
                [base + '.exe']):
        p = subprocess.run(cmd, capture_output=True, text=True, errors='replace', cwd=ROOT, timeout=60)
        if p.returncode:
            return None, (p.stdout + p.stderr)[:400]
    return re.split(r'^#\d+\n', p.stdout, flags=re.M)[1:], ''

def check(job):
    src, want = job
    try:
        got, why = answer(src)
    except subprocess.TimeoutExpired:
        got, why = None, 'timeout'
    if got is None or len(got) != len(want):
        return [f'{src}: {why or "missing output"}']
    return [f'{src}: case {i}' for i, (a, b) in enumerate(zip(got, want)) if a.split() != b.split()]

os.makedirs(WORK, exist_ok=True)
jobs = []
for seed in range(int(sys.argv[1]), int(sys.argv[2])):
    text, _, want = gen.prog(seed)
    src = os.path.join(WORK, f's{seed}.or')
    with open(src, 'w') as f:
        f.write(text)
    jobs.append((src, want))
with ThreadPoolExecutor(3) as pool:
    bad = [line for found in pool.map(check, jobs) for line in found]
print('\n'.join(bad + [f'{len(jobs)} programs, {len(bad)} wrong']))
sys.exit(bool(bad))
