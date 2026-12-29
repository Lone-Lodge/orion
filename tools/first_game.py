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
            word = re.match(r'(define|type|use|component|event|singleton|system|thing|template|lantern)?\s*(\w+)', line)
            name = (word[1] or '', word[2])
            parts[name] = notes + [line]
            notes = []
        elif line.startswith('#'):
            notes.append(line)
        elif line:
            parts[name].append(line)
    return parts


def steps():
    game, scene = {}, {}
    for section in re.split(r'^## (?=\d)', open(GUIDE, encoding='utf-8').read(), flags=re.M)[1:]:
        blocks = re.findall(r'^```(orion|start\.scene)\n(.*?)^```', section, re.M | re.S)
        if not blocks:
            continue
        for kind, body in blocks:
            here = game if kind == 'orion' else scene
            for name, new in parts_of(body).items():
                # The comment above what is replaced stays, unless there is a new one.
                old = here.get(name, [])
                here[name] = new if new[0].startswith('#') else [l for l in old if l.startswith('#')] + new
        uses = [p for k, p in game.items() if k[0] == 'use']
        rest = [p for k, p in game.items() if k[0] != 'use']
        yield '\n'.join(sum(uses, [])) + '\n\n' + '\n\n'.join('\n'.join(p) for p in rest) + '\n', '\n\n'.join('\n'.join(p) for p in scene.values()) + '\n'


def main():
    all_steps = list(steps())
    if '--steps' in sys.argv:
        into = sys.argv[sys.argv.index('--steps') + 1]
        for i, (game, scene) in enumerate(all_steps, 1):
            os.makedirs(f'{into}/{i}/scenes', exist_ok=True)
            open(f'{into}/{i}/lyktorna.or', 'w', encoding='utf-8', newline='\n').write(game)
            open(f'{into}/{i}/scenes/start.scene', 'w', encoding='utf-8', newline='\n').write(scene)
        return
    stale = False
    for name, text in zip(('lyktorna.or', 'scenes/start.scene'), all_steps[-1]):
        path = os.path.join(HERE, name)
        if '--check' in sys.argv:
            if not os.path.exists(path) or open(path, encoding='utf-8').read() != text:
                print(f'  examples/first/{name} is not what docs/FIRST_GAME.sv.md says: python3 tools/first_game.py')
                stale = True
        else:
            open(path, 'w', encoding='utf-8', newline='\n').write(text)
    sys.exit(stale)


main()
