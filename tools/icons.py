"""Makes orbs/icons/tools.icons of the drawings in orbs/icons/library and orbs/icons/more.

The drawings are lines with a thickness, and `ui` fills outlines: each line is turned into the
outline round it, and what lies over each other becomes one shape. Run it after a drawing is
added or changed:

    pip install skia-pathops
    python3 -I tools/icons.py
"""

import math
import pathlib
import re
import xml.etree.ElementTree as xml

import pathops

ORB = pathlib.Path(__file__).resolve().parent.parent / "orbs" / "icons"
ACROSS = 24


def numbers_of(text):
    return [float(n) for n in re.findall(r"-?(?:\d+\.?\d*|\.\d+)(?:e-?\d+)?", text)]


def round_part(pen, cx, cy, rx, ry, from_quarter, first=False):
    """A quarter of an oval, clockwise, that begins to the right (0), under (1), left (2) or over (3)."""
    ways = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    a, b = ways[from_quarter % 4], ways[(from_quarter + 1) % 4]
    k = 0.5522847498
    at = lambda x, y: (cx + rx * x, cy + ry * y)
    if first:
        pen.moveTo(at(*a))
    pen.curveTo(at(a[0] + k * b[0], a[1] + k * b[1]), at(b[0] + k * a[0], b[1] + k * a[1]), at(*b))


def arc(pen, x0, y0, rx, ry, large, sweep, x, y):
    dx, dy = (x0 - x) / 2, (y0 - y) / 2
    grow = max(1, math.sqrt((dx / rx) ** 2 + (dy / ry) ** 2))
    rx, ry = rx * grow, ry * grow
    under = (rx * dy) ** 2 + (ry * dx) ** 2
    k = math.sqrt(max(0, ((rx * ry) ** 2 - under) / under)) * (-1 if large == sweep else 1)
    cx, cy = k * rx * dy / ry + (x0 + x) / 2, -k * ry * dx / rx + (y0 + y) / 2
    a = math.atan2((y0 - cy) / ry, (x0 - cx) / rx)
    turn = math.atan2((y - cy) / ry, (x - cx) / rx) - a
    if sweep and turn < 0:
        turn += 2 * math.pi
    if not sweep and turn > 0:
        turn -= 2 * math.pi
    parts = max(1, math.ceil(abs(turn) / (math.pi / 2) - 1e-6))
    step = turn / parts
    k = 4 / 3 * math.tan(step / 4)
    for i in range(parts):
        b, c = a + step * i, a + step * (i + 1)
        end = (x, y) if i == parts - 1 else (cx + rx * math.cos(c), cy + ry * math.sin(c))
        pen.curveTo((cx + rx * (math.cos(b) - k * math.sin(b)), cy + ry * (math.sin(b) + k * math.cos(b))),
                    (cx + rx * (math.cos(c) + k * math.sin(c)), cy + ry * (math.sin(c) - k * math.cos(c))), end)


def draw(pen, d):
    """The letters of a path. An arc is as wide as it is told only when it does not lie aslant, which none here does."""
    x = y = sx = sy = 0.0
    last = None
    is_open = False
    for letter, rest in re.findall(r"([A-Za-z])([^A-Za-z]*)", d):
        up = letter.upper()
        ns = numbers_of(rest)
        many = {"M": 2, "L": 2, "H": 1, "V": 1, "Q": 4, "T": 2, "C": 6, "S": 4, "A": 7, "Z": 0}[up]
        if up == "Z":
            pen.closePath()
            is_open, x, y, last = False, sx, sy, None
            continue
        assert ns and len(ns) % many == 0, f"{letter}{rest}"
        for i in range(0, len(ns), many):
            n = ns[i:i + many]
            near = (x, y) if letter.islower() else (0, 0)
            at = lambda j: (n[j] + near[0], n[j + 1] + near[1])
            if up == "M" and i == 0:
                if is_open:
                    pen.endPath()
                x, y = at(0)
                sx, sy = x, y
                pen.moveTo((x, y))
                is_open, last = True, None
                continue
            if not is_open:
                pen.moveTo((x, y))
                is_open = True
            if up in "ML":
                x, y = at(0)
                pen.lineTo((x, y))
            elif up == "H":
                x = n[0] + near[0]
                pen.lineTo((x, y))
            elif up == "V":
                y = n[0] + near[1]
                pen.lineTo((x, y))
            elif up in "QT":
                mid = at(0) if up == "Q" else (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == "Q" else (x, y)
                x, y = at(many - 2)
                pen.qCurveTo(mid, (x, y))
                last = ("Q", mid)
                continue
            elif up in "CS":
                a = at(0) if up == "C" else (2 * x - last[1][0], 2 * y - last[1][1]) if last and last[0] == "C" else (x, y)
                b = at(many - 4)
                x, y = at(many - 2)
                pen.curveTo(a, b, (x, y))
                last = ("C", b)
                continue
            else:
                end = at(5)
                arc(pen, x, y, n[0], n[1], n[3] != 0, n[4] != 0, *end)
                x, y = end
            last = None
    if is_open:
        pen.endPath()


def piece(kind, said):
    path = pathops.Path()
    pen = path.getPen()
    n = lambda name, other=0.0: float(said.get(name, other))
    if kind == "path":
        draw(pen, said["d"])
    elif kind == "circle":
        for quarter in range(4):
            round_part(pen, n("cx"), n("cy"), n("r"), n("r"), quarter, quarter == 0)
        pen.closePath()
    elif kind == "rect":
        x, y, w, h = n("x"), n("y"), n("width"), n("height")
        r = min(n("rx", said.get("ry", 0)), w / 2, h / 2)
        if r == 0:
            draw(pen, f"M{x} {y}H{x + w}V{y + h}H{x}Z")
        else:
            draw(pen, f"M{x + r} {y}H{x + w - r}A{r} {r} 0 0 1 {x + w} {y + r}V{y + h - r}A{r} {r} 0 0 1 {x + w - r} {y + h}"
                      f"H{x + r}A{r} {r} 0 0 1 {x} {y + h - r}V{y + r}A{r} {r} 0 0 1 {x + r} {y}Z")
    else:
        raise SystemExit(f"a drawing with <{kind}>, which this cannot turn into an outline")
    return path


def outline(file):
    root = xml.parse(file).getroot()
    assert root.get("viewBox") == f"0 0 {ACROSS} {ACROSS}", file
    whole = pathops.Path()
    for part in root:
        said = {**{k: root.get(k) for k in ("fill", "stroke", "stroke-width")}, **part.attrib}
        kind = part.tag.split("}")[-1]
        if said["fill"] != "none":
            piece(kind, said).draw(whole.getPen())
        if said["stroke"] != "none":
            lines = piece(kind, said)
            lines.stroke(float(said["stroke-width"]), pathops.LineCap.ROUND_CAP, pathops.LineJoin.ROUND_JOIN, 4)
            lines.convertConicsToQuads()
            lines.simplify(fix_winding=True, keep_starting_points=False)
            lines.draw(whole.getPen())
    whole.convertConicsToQuads()
    whole.simplify(fix_winding=True, keep_starting_points=False)
    return told(whole)


def short(v):
    said = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if said in ("-0", "") else said


def told(path):
    letters = {pathops.PathVerb.MOVE: "M", pathops.PathVerb.LINE: "L", pathops.PathVerb.QUAD: "Q",
               pathops.PathVerb.CUBIC: "C", pathops.PathVerb.CLOSE: "Z"}
    return "".join(letters[verb] + " ".join(short(v) for p in points for v in p) for verb, points in path)


def main():
    lines = []
    seen = set()
    for folder in ("library", "more"):
        for file in sorted((ORB / folder).glob("*.svg")):
            name = file.stem.replace("-", " ")
            assert name not in seen, name
            seen.add(name)
            lines.append(f'    "{name}": "{outline(file)}"')
    (ORB / "tools.icons").write_text(f"across = {ACROSS}\nshapes = {{\n" + ",\n".join(lines) + "\n}\n", newline="\n")
    print(f"{len(seen)} icons, {(ORB / 'tools.icons').stat().st_size} bytes")


main()
