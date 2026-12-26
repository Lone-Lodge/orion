#!/usr/bin/env python3
"""A font with just the letters that some files use, small enough to carry in a game.

    pip install fonttools
    python tools/font_for.py NotoSansJP.ttf ja.ttf ja.lines            # what is in the files
    python tools/font_for.py --weight 600 Cairo.ttf ar.ttf ar.lines

Everything a letter needs comes with it: the shapes Arabic letters take beside each other, marks and
kerning. A font of many weights is fixed at one. The digits, the signs of ASCII and the names of
months and days from orbs/language come too. Only TrueType outlines (.ttf) can be read by `typeface`.
Mind the licence of the font: with the Open Font License its text has to follow, and a font whose
name is reserved has to be called something else when it is changed.
"""
import argparse
import pathlib
import sys

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

ask = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ask.add_argument('font')
ask.add_argument('out')
ask.add_argument('files', nargs='+', help='files of lines, or any text')
ask.add_argument('--weight', type=float, default=400)
ask.add_argument('--stretched', action='store_true', help='with the letters of `stretched` in orbs/language')
said = ask.parse_args()

letters = set(map(chr, range(32, 127))) | set('…–—‘’“”«»·−\u00a0\u202f')
if said.stretched:
    letters |= set('ÅÇÐÉĜÎĶĻÑÖÞŔŠŢÛÝåçðéĝîķļñöþŕšţûýž')
manners = pathlib.Path(__file__).parent.parent / 'orbs/language/assets/languages.txt'
rows = {row.split('|')[0]: row for row in manners.read_text(encoding='utf-8').splitlines()}
for name in said.files:
    text = pathlib.Path(name).read_text(encoding='utf-8-sig')
    letters |= set(text)
    first = next((row for row in text.splitlines() if row.startswith('language ')), '')
    tag = first[9:].split('=')[0].strip()
    row = rows.get(tag, rows.get(tag.split('-')[0], ''))
    letters |= set(row)
    if len(row.split('|')) > 2:
        letters |= {chr(ord(row.split('|')[2]) + i) for i in range(10)}

font = TTFont(said.font)
if 'glyf' not in font:
    sys.exit(f'{said.font} has no TrueType outlines')
if 'fvar' in font:
    fixed = {a.axisTag: max(a.minValue, min(a.maxValue, said.weight)) if a.axisTag == 'wght' else a.defaultValue for a in font['fvar'].axes}
    font = instancer.instantiateVariableFont(font, fixed)
there = font.getBestCmap()
lacking = sorted(c for c in letters if ord(c) > 32 and ord(c) not in there and not 0x200b <= ord(c) <= 0x2069)

wanted = Options()
wanted.layout_features = ['ccmp', 'isol', 'init', 'medi', 'fina', 'rlig', 'liga', 'mark', 'mkmk', 'kern']
wanted.hinting = False
wanted.notdef_outline = True
wanted.name_IDs = [0, 1, 2, 13, 14]
less = Subsetter(wanted)
less.populate(unicodes=[ord(c) for c in letters])
less.subset(font)
font.save(said.out)
print(f'{said.out}: {pathlib.Path(said.out).stat().st_size // 1024} KB, {len(font.getGlyphOrder())} glyphs')
if lacking:
    print('not in this font: ' + ''.join(lacking))
