# The page for claude.ai. First: orbit package bramblewick.or web --live. Then: python3 page.py [the folder it was packed in]
import re, subprocess, sys, time
from pathlib import Path
here = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)
s = (here / 'dist/bramblewick-web/index.html').read_text()
s = '\n'.join(l for l in s.split('\n') if not l.startswith(('<link rel="manifest"', '<link rel="icon"', '<link rel="apple-touch-icon"')))
assert len(re.findall('<title>[^<]*</title>', s)) == 1
s = re.sub('<title>[^<]*</title>', '<title>Bramblewick</title>\n<meta name="claude:search" content="Bramblewick, a castle of our own on a crag in a misty lake, to build on by hand in Orion Engine. Draw towers, halls, walls, houses, roads and stairs, shape the land and the water, plant woods and ivy, and turn the hour, the season and the weather. Works with mouse and keys.">', s, count=1)
# It sends its numbers, and why it did not start, to the page's own database.
built = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()) + ' ' + subprocess.run(['git', '-C', str(here), 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True).stdout.strip()
assert s.count('<canvas id="screen"></canvas>') == 1
s = s.replace('<canvas id="screen"></canvas>', '<canvas id="screen" data-meter="64" data-built="' + built + '"></canvas>')
old = 'const share = async (file, words) => {'
assert s.count(old) == 1
# On claude.ai a picture is saved with the `downloads` capability, which the page declares.
s = s.replace(old, old + "\n    const saver = await globalThis.claude?.use?.('downloads');\n    if (saver) try { await saver.save({ filename: file.name, data: file }); return 2; } catch { return 3; }")
(here / 'dist/page.html').write_text(s)
print(len(s))
