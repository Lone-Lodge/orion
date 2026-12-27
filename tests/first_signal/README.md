# First Signal

Match three pulses. Press A for blue and L for amber. Green means you won,
red means you missed. R starts over. Closing and reopening resumes the last
pulse, including a finished round. A missing or unreadable save starts at blue.

## From an empty template to two packages

Use Bash from the checkout root on Linux with Clang, wasm-ld, X11 and
Vulkan development libraries. Build the tools once if needed with
`bash tools/bootstrap.sh --no-tests`. Use a Vulkan-capable display to play.

```bash
set -eo pipefail
export PATH="$PWD/dist:$PATH"
fixture="$PWD/tests/first_signal"
work=$(mktemp -d)
echo "$work"
cd "$work"
orbit.exe new signal
cd signal
cp "$fixture"/*.or .
export ORION_SAVES="$work/test-saves"
orbit.exe run check.or | grep -Fx 'PASS resume win loss'
export ORION_SAVES="$work/play-saves"
orbit.exe build signal.or
orbit.exe web signal.or
orbit.exe package signal.or linux web
mkdir ../native ../page ../away
tar xzf dist/signal-0.1-linux.tar.gz -C ../native
unzip -q dist/signal-0.1-web.zip -d ../page
cd ../away
../native/signal/signal
# After closing the game, serve the extracted web package on localhost.
python3 -m http.server 8000 --bind 127.0.0.1 --directory ../page/signal
```

Open http://127.0.0.1:8000 in a WebGPU browser. On each target press A,
restart or reload, then press L and A for green. Press R then L for red.

## What changed and what to watch for

- The root README starts with `orbit new`. Keep its Orbit.toml so
  `use beacon` finds the adjacent public rules as described in
  [ENGINE](../../docs/ENGINE.md). Replace signal.or with the
  [GPU](../../orbs/gpu/README.md) frame loop. The template scene and
  config are unused. The two keys come from [window](../../orbs/window/README.md).
- ENGINE describes windowless plug tests. This game uses a plain function,
  so run check.or directly with the README's single-file run command.
  It saves after A, loads and checks both paths and a locked loss.
  Use a fresh [save](../../orbs/save/README.md) directory so stale progress
  cannot hide a failed write. The check deliberately leaves stage one saved.
- The README's standalone build example suggested a binary beside the
  file. Inside this project the Linux ELF is build/signal_cli.exe.
  Build the game after the check because the project output name is shared.
- The README describes a Wasm module and host. This graphical build also
  gives signal.html. Use [ship](../../orbs/ship/README.md) for distribution.
  The web ZIP contains a signal/ folder with index.html, a manifest, an
  icon and keeper.js. Serve the whole extracted folder.
- The native binary contains absolute source locations for diagnostics.
  A Linux file trace during startup and restore showed no checkout access.
  Review path disclosure before distributing a private build.
