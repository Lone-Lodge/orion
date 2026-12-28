# Broken-file checks

## Run

From the repository root in PowerShell, with the compiler and orbit built

```powershell
bash tools/bootstrap.sh --no-tests
Push-Location tests/broken_files
../../dist/orbit.exe build src/main.or
Pop-Location
python tests/broken_files/gate.py
python tests/broken_files/atomic_save.py
```

The gate uses seed 73129, a 19-second shared deadline, a one-second limit per
probe, and a 512 MiB process memory limit. Windows uses a Job Object and POSIX
uses RLIMIT_AS. A missing probe, timeout, process failure or incorrect result
fails the gate. The individual programs accept an optional integer seed, for
example `python tests/broken_files/fuzz_png.py 7`. Build the probe again after
`orbit test`, which uses the same output path.

Run the seven orb suites and the additional leak check from this directory

```powershell
Push-Location tests/broken_files
$env:ORION_SAVES = Join-Path $PWD 'build/test-saves'
../../dist/orbit.exe test
$env:ORION_LEAKS = '1'
../../dist/orbit.exe test
Remove-Item Env:ORION_LEAKS
Remove-Item Env:ORION_SAVES
Pop-Location
```

The atomic test uses its own temporary save directory and kills only its
own child after observing the temporary .new file. It compares the old
save byte for byte. It requires enough temporary disk space for 32 MiB.

## Coverage and results

The Windows run at origin/dev ad8ed8ae tried 251 inputs with seed 73129.
Save 27, scene 40, config 41, rules 42, assets 34, JSON 34, PNG 33.
The final gate completed in 5.30 seconds after the native asset-path leak fix.
Both normal and leak-enabled runs passed all 33 orb tests.
The interrupted-save test preserved the 109-byte old save on its first attempt.

The scene and rules orbs do not define separate file formats. Scene uses the
config reader and rules consumes typed lines. The probe reads a line type of its own and checks the latter's
minimum point count and positive dimensions before use. Assets transports
bytes and the probe checks byte preservation followed by JSON decoding.
Text-value comparisons use an independent model of the restricted fixture
grammar. JSON uses Python's JSON parser as an additional oracle. The suite
includes fixed targeted cases and seeded mutations. It is not exhaustive
coverage of every grammar production or every possible file.

## Findings, highest severity first

| Cause | Small reproduction | Resolution |
| --- | --- | --- |
| Unbounded JSON object recursion | An object nested 202 times around `{}` | Bound both object and tree readers at 200 levels. |
| Unchecked save structure | A validly rehashed truth payload containing byte 2 | Walk the saved shape and payload before returning or migrating. Reject invalid counts and bound shape size. |
| Unchecked PNG Huffman lengths and incomplete streams | `[15]` or `[1, 1, 1]` as code lengths; a 1x1 PNG with a modified Adler checksum | Reject oversubscribed codes, check stream completion, checksum and row filters. |
| Recursive config paths | `a` followed by 41 copies of `.a` and ` = 1` | Limit path depth before recursive insertion. |
| PNG framing and dimensions | A 1x1 PNG with one IHDR CRC byte flipped | Check signature, chunk sizes, CRCs, critical chunks and supported header combinations before decoding. Bound pixel count. |
| Invalid JSON strings | `{"a":"\q"}` or an unpaired \uD800 | Validate escapes and UTF-8. Decode valid surrogate pairs. |
| Invalid config encoding | `a = 1` followed by newline and byte FF | Report the invalid UTF-8 location. |
| Skipped config input | `    at = 7` as the first line | Parse the first line once and report unexpected indentation. |
| Floating-point overflow | `x = ` followed by forty 9s for an f32 field | Reject values outside the target width. |
| JSON exponent loss and overflow | `{"x":1e3}` or `1e999` | Apply exponents to whole-number reads and reject nonfinite results. Reject large exponent results that would lose integer precision. |
| JSON leading zero | `{"x":01}` | Reject the second digit. |
| Save header ambiguity | Replace the newline after the shape length with a space | Require a decimal length and newline, and identify unsupported save versions. |
| RGB transparency | A 1x1 RGB PNG with a matching tRNS sample | Preserve the transparent alpha in the decoded pixel. |
| Asset path allocation leak | `repros/folder_beside.or` with leak checking | Read the executable path into the native stack buffer directly. |

The file-level regression tests live with the relevant orbs. The asset
reproduction uses the native implementation and previously exited 71 with
one text left behind. Build it from `tests/broken_files` with
`$env:ORION_LEAKS='1'; ../../dist/orbit.exe build repros/folder_beside.or`,
then run `./build/broken_files_cli.exe`. The fixed version exits 0.
The normal atomic replacement implementation already
kept the old save whole in the interruption test.

## Verification and limits

Commands used for final verification

```powershell
git fetch origin
git rebase origin/dev
bash tools/bootstrap.sh --no-tests
Push-Location tests/broken_files
$env:ORION_SAVES = Join-Path $PWD 'build/test-saves'
../../dist/orbit.exe test
$env:ORION_LEAKS = '1'
../../dist/orbit.exe test
Remove-Item Env:ORION_LEAKS
Remove-Item Env:ORION_SAVES
../../dist/orbit.exe build src/main.or
Pop-Location
python tests/broken_files/gate.py
python tests/broken_files/atomic_save.py
```

No compiler orb, renderer, GPU, engine, material, flaws, launcher, template,
Showcase or workflow files were changed. The native runtime change is limited
to the asset path lookup. No full repository gates, browser builds, other
operating systems, long fuzz campaigns or power-loss tests were run. The
interruption test covers process termination while the temporary file exists.
It does not establish durability across power loss. Resource caps can reject
very large otherwise valid files. The gate cannot establish correctness for
all hostile inputs.
