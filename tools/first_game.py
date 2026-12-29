# The game in docs/FIRST_GAME.sv.md, put together as its reader does it: what has a name
# that is there already takes its place, and the rest is put last.
#
#   python3 tools/first_game.py            # write examples/first
#   python3 tools/first_game.py --check    # fail if it is not what the guide says
#   python3 tools/first_game.py --steps D  # the game after every step, in D/1, D/2 ...
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(ROOT, 'docs', 'FIRST_GAME.sv.md')
HERE = os.path.join(ROOT, 'examples', 'first')


def parts_of(code):
    """Each thing at the outermost level, with the comment above it, by its name."""
    parts, notes, name = {}, [], None
    for line in code.splitlines():
        if line and line[0] not in ' #':
            word = re.match(r'(define|type|use|component|event|singleton|system|thing|template|lantern|panel)?\s*(\w+)', line)
            name = (word[1] or '', word[2])
            parts[name] = notes + [line]
            notes = []
        elif line.startswith('#'):
            notes.append(line)
        elif line:
            parts[name].append(line)
    return parts


def steps():
    game, scene, shown = {}, {}, {}
    for section in re.split(r'^## (?=\d)', open(GUIDE, encoding='utf-8').read(), flags=re.M)[1:]:
        blocks = re.findall(r'^```(orion|start\.scene|\w+\.ui)\n(.*?)^```', section, re.M | re.S)
        if not blocks:
            continue
        for kind, body in blocks:
            here = game if kind == 'orion' else scene if kind == 'start.scene' else shown.setdefault(f'ui/{kind}', {})
            for name, new in parts_of(body).items():
                # The comment above what is replaced stays, unless there is a new one.
                old = here.get(name, [])
                here[name] = new if new[0].startswith('#') else [l for l in old if l.startswith('#')] + new
        uses = [p for k, p in game.items() if k[0] == 'use']
        rest = [p for k, p in game.items() if k[0] != 'use']
        yield {'lyktorna.or': '\n'.join(sum(uses, [])) + '\n\n' + joined(rest), 'scenes/start.scene': joined(scene.values()), **{name: joined(p.values()) for name, p in shown.items()}}


def joined(parts):
    return '\n\n'.join('\n'.join(p) for p in parts) + '\n'


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8', newline='\n').write(text)


def main():
    all_steps = list(steps())
    if '--steps' in sys.argv:
        into = sys.argv[sys.argv.index('--steps') + 1]
        for i, files in enumerate(all_steps, 1):
            for name, text in files.items():
                write(f'{into}/{i}/{name}', text)
        return
    stale = False
    for name, text in all_steps[-1].items():
        path = os.path.join(HERE, name)
        if '--check' in sys.argv:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
                print(f'  examples/first/{name} is not what docs/FIRST_GAME.sv.md says: python3 tools/first_game.py')
                stale = True
        else:
            write(path, text)
    sys.exit(stale)


main()
