# The page for claude.ai. First: orbit package vardeld.or web --live. Then: python3 page.py [the folder it was packed in]
import re, subprocess, sys, time
from pathlib import Path
here = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent)
s = (here / 'dist/vardeld-web/index.html').read_text()
s = '\n'.join(l for l in s.split('\n') if not l.startswith(('<link rel="manifest"', '<link rel="icon"', '<link rel="apple-touch-icon"')))
s, n = re.subn('<title>[^<]*</title>', '<title>Vårdeld</title>\n<meta name="claude:search" content="Vårdeld, an action game in the plane, seen aslant from above, made in Orion Engine. One night on a dark heath with a fire that is life, light and strength: strike, leap and flare against hordes out of Nordic tales, feed five cold beacons to choose powers, and hold out until the Mare comes and the sun rises. A run is about six minutes. Mouse and keys, or a pad.">', s)
assert n == 1
# It sends its numbers, and why it did not start, to the page's own database.
built = time.strftime('%Y-%m-%d %H:%M UTC', time.gmtime()) + ' ' + subprocess.run(['git', '-C', str(here), 'rev-parse', '--short=8', 'HEAD'], capture_output=True, text=True).stdout.strip()
assert s.count('<canvas id="screen"></canvas>') == 1
s = s.replace('<canvas id="screen"></canvas>', '<canvas id="screen" data-meter="64" data-built="' + built + '"></canvas>')
(here / 'dist/page.html').write_text(s)
print(len(s))
