#!/usr/bin/env python3
"""copies.py - what is copied stays as it was, whatever is written in the other one.

    python3 tools/copies.py                  # 20 programs, seed 1
    PROGRAMS=1000 SEED=7 python3 tools/copies.py
    python3 tools/copies.py --less 40210     # that program, with only the lines that the fault needs

twin.py tries every form a little. This tries one promise a lot: a value is one's own. Records in
records in lists in tables are copied, and then written through `edit` parameters (two or three
parts of the same value in one call), loops, lambdas, tasks and turns of a parallel loop. Orion
shares the memory until someone writes, so each way to write has to see that someone else has it
too; Python copies all of it at once, and the two must print the same. Each program has types of
its own. The seed of a program is SEED and then one more for each.
"""
import os, random, re, subprocess, sys, threading
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORBIT = os.path.join(ROOT, "dist/orbit.exe")
WORK = os.path.join(ROOT, "dist/.copies")
# What Orion is right to refuse in a program made by lot: a name nobody reads, a turn of a parallel loop that writes in a
# table, and a place asked for that is known not to be there.
RIGHT = ("never read", "shared by them", "there is no item", "the table has no key")

# Kinds: N number, F f32, S text, V P U Q W records, L a list of, T a table of, MP maybe P, CH a choice.
# What a record can have; each program takes some of it, and more than half of them the small ones, where faults show sooner.
BIG = {
 "V": [("x", "N"), ("y", "N"), ("h", "F")],
 "P": [("n", "N"), ("xs", "LN"), ("s", "S"), ("v", "V"), ("n2", "N"), ("vs", "LV"), ("f", "F")],
 "U": [("v", "V"), ("xs", "LN"), ("n", "N"), ("p", "P"), ("b", "N"), ("pr", "V")],
 "Q": [("p", "P"), ("m", "N"), ("ps", "LP"), ("t", "TP"), ("o", "MP"), ("c", "CH"), ("u", "U"), ("v", "V"), ("xs", "LN"), ("us", "LU"), ("n", "N")],
 "W": [("q", "Q"), ("k", "N"), ("qs", "LQ"), ("tq", "TQ"), ("p2", "P"), ("u", "U"), ("xs", "LN"), ("v", "V")],
}
# the field that a type always has
MUST = {"V": "x", "P": "xs", "U": "v", "Q": "p", "W": "q"}
ITEM = {"LV": "V", "LU": "U", "LN": "N", "LP": "P", "LQ": "Q", "TP": "P", "TQ": "Q"}
# what a kind is called in Orion
OR = {"V": "V", "U": "U", "LV": "list of V", "LU": "list of U", "F": "f32", "N": "number", "S": "text", "LN": "list of number", "P": "P", "Q": "Q", "W": "W",
      "LP": "list of P", "TP": "table of P", "LQ": "list of Q", "TQ": "table of Q", "MP": "maybe P", "CH": "Ch"}
REC = {}   # the records of the program that is made now
SMALL = {"V": [("x", "N")], "P": [("xs", "LN"), ("ys", "LN"), ("n", "N")], "U": [("v", "V"), ("p", "P"), ("p2", "P"), ("n", "N"), ("xs", "LN")],
         "Q": [("p", "P"), ("u", "U"), ("n", "N"), ("xs", "LN"), ("ps", "LP")], "W": [("q", "Q"), ("u", "U"), ("k", "N"), ("xs", "LN")]}

def types(r):
    "types of this program, chosen anew, and what makes one of each"
    small = r.random() < .6
    for t, fs in (SMALL if small else BIG).items():
        k = (0 if t == "V" else 2) if small else r.randint(1, 3) if t in "VP" else r.randint(2, 4)
        pick = [f for f in fs if f[0] == MUST[t]] + r.sample([f for f in fs if f[0] != MUST[t]], min(k, len(fs) - 1)); r.shuffle(pick); REC[t] = pick
    o, p = [], []
    for t in "VPUQW":
        o.append("type %s: %s" % (t, ", ".join("%s: %s" % (f, OR[x]) for f, x in REC[t])))
        if t == "P": o.append("type Ch: one(P, number), two(list of P), nil")
    def v(t, i, py):
        if t in "NF": return "n + %d" % i if i else "n"
        if t == "S": return '"s"'
        if t == "LN": return "[n, n + %d]" % (i + 1)
        if t in REC: return "m%s(n + %d)" % (t.lower(), i)
        if t in ITEM:
            x, y = v(ITEM[t], i + 10, py), v(ITEM[t], i + 20, py); return "[%s, %s]" % (x, y) if t[0] == "L" else '{"a": %s, "b": %s}' % (x, y)
        if t == "MP": return ("%s" if py else "some(%s)") % v("P", i + 3, py)
        return ('Ch("one", %s, 3)' if py else "one(%s, 3)") % v("P", i + 4, py)
    for t in "VPUQW":
        o.append("define m%s(n: number) -> %s: %s{%s}" % (t.lower(), t, t, ", ".join("%s: %s" % (f, "(%s) as f32" % v(x, i, 0) if x == "F" else v(x, i, 0)) for i, (f, x) in enumerate(REC[t]))))
        p.append("def m%s(n): return %s(%s)" % (t.lower(), t, ", ".join("%s=%s" % (f, v(x, i, 1)) for i, (f, x) in enumerate(REC[t]))))
    o.append("define on given item (edit x: item, f: function(edit item)): f(edit x)")
    return "\n".join(o) + "\n", "\n".join(p) + "\n"

HEAD_P = '''import copy
C = copy.deepcopy
class R:
    def __init__(self, /, **k): self.__dict__.update(k)
    def __eq__(a, b): return type(a) is type(b) and a.__dict__ == b.__dict__
class P(R): pass
class Q(R): pass
class W(R): pass
class V(R): pass
class U(R): pass
class Ch:
    def __init__(s, k, *v): s.k = k; s.v = list(v)
def sh(x, top=False):
    if x is None: return "none"
    if isinstance(x, bool): return "true" if x else "false"
    if isinstance(x, (int, float)): return str(int(x)) if x == int(x) else repr(x)
    if isinstance(x, str): return x if top else '"' + x + '"'
    if isinstance(x, list): return "[" + ", ".join(sh(y) for y in x) + "]"
    if isinstance(x, tuple): return "(" + ", ".join(sh(y) for y in x) + ")"
    if isinstance(x, dict): return "{" + ", ".join('"%s": %s' % (k, sh(v)) for k, v in x.items()) + "}"
    if isinstance(x, Ch): return x.k + ("(" + ", ".join(sh(y) for y in x.v) + ")" if x.v else "")
    return type(x).__name__ + "{" + ", ".join(k + ": " + ("some(" + sh(v) + ")" if k == "o" and v is not None else sh(v)) for k, v in x.__dict__.items()) + "}"
'''

def apart(a, b):
    "two places that cannot be the same: they part at a field, or begin at two names"
    A, B = [re.findall(r'\.\w+|\[[^\]]+\]|^\w+', x) for x in (a, b)]
    for x, y in zip(A, B):
        if x != y: return x[0] != '[' and (A[0] != B[0] or '[' not in a + b)
    return False

class G:
    "one program: the lines in Orion, and beside each the same in Python"
    def __init__(g, seed): g.r = random.Random(seed); g.ho, g.hp = types(g.r); g.c = 0; g.o = []; g.p = []; g.fns = []; g.helpers = set()
    def nm(g, b): g.c += 1; return "%s%d" % (b, g.c)
    def both(g, d, a, b=None): g.o.append("    " * d + a); g.p.append("    " * d + (a if b is None else b))
    def paths(g, scope, want, edit):
        out = []
        idx = [n for n, t, e in scope if t == "I"]
        def walk(path, t, depth, root):
            if t == want: out.append((path, root))
            if depth > 5: return
            if t in REC:
                for f, ft in REC[t]: walk(path + "." + f, ft, depth + 1, root)
            elif t in ITEM:
                keys = ['"a"', '"b"'] if t[0] == "T" else ["0", "1"] + idx
                walk(path + "[" + g.r.choice(keys) + "]", ITEM[t], depth + 1, root)
        for n, t, e in scope:
            if t != "I" and (e or not edit): walk(n, t, 0, n)
        return out
    def path(g, scope, want, edit=False, no=None):
        ps = [x for x in g.paths(scope, want, edit) if x[1] != no]
        if not ps: return None
        # as many short as long ones
        roots = sorted({x[1] for x in ps}); rt = g.r.choice(roots)
        return g.r.choice([x for x in ps if x[1] == rt])
    def val(g, scope, t, d=0):
        "(orion, python) an expression of the type"
        r = g.r
        if t == "N":
            x = g.path(scope, "N")
            if x and r.random() < .5: return x[0] + " + 1", x[0] + " + 1"
            v = str(r.choice([1, 2, 7, 0.5, 30, 99.5])); return v, v
        if t == "F": v = str(r.choice([1, 2, 0.5, 99.5])); return v, v
        if t == "S": w = r.choice('xyzw'); return '"%s"' % w, '"%s"' % w
        x = g.path(scope, t)
        if x and (d > 2 or r.random() < .6): return x[0], "C(%s)" % x[0]
        if t in REC and (d > 1 or r.random() < .3): s = "m%s(%d)" % (t.lower(), r.randint(100, 900)); return s, s
        if t in REC:
            fs = [(f, g.val(scope, ft, d + 1)) for f, ft in REC[t]]
            return t + "{" + ", ".join("%s: %s" % (f, v[0]) for f, v in fs) + "}", t + "(" + ", ".join("%s=%s" % (f, v[1]) for f, v in fs) + ")"
        if t in ITEM:
            a, b = g.val(scope, ITEM[t], d + 1), g.val(scope, ITEM[t], d + 1)
            if t[0] == "L": return "[%s, %s]" % (a[0], b[0]), "[%s, %s]" % (a[1], b[1])
            return '{"a": %s, "b": %s}' % (a[0], b[0]), '{"a": %s, "b": %s}' % (a[1], b[1])
        if t == "MP":
            if r.random() < .2: return "none", "None"
            v = g.val(scope, "P", d + 1); return "some(%s)" % v[0], v[1]
        if t == "CH":
            k = r.random()
            if k < .1: return "nil", 'Ch("nil")'
            if k < .6: v = g.val(scope, "P", d + 1); return "one(%s, 3)" % v[0], 'Ch("one", %s, 3)' % v[1]
            v = g.val(scope, "LP", d + 1); return "two(%s)" % v[0], 'Ch("two", %s)' % v[1]
    def show(g, d, e): g.both(d, 'print_line("%s {%s}")' % (e, e), 'print("%s " + sh(%s, True))' % (e, e))
    def stmt(g, scope, d, deep):
        r = g.r; k = r.random()
        if r.random() < .25: return g.more(scope, d, deep)
        if r.random() < .25 and g.fns: return g.call(scope, d)
        if r.random() < .35: return g.parts(scope, d)
        if k < .17:   # several writes in a row, to the same root
            for _ in range(r.randint(1, 3)):
                x = g.path(scope, r.choice(["N", "N", "S", "LN", "F"]), True)
                if x: g.write(scope, d, x)
        elif k < .33:
            t = r.choice(["V", "V", "U", "U", "P", "P", "Q", "Q", "LP", "TP", "LQ", "TQ", "MP", "CH", "LN", "W", "LV", "LU"])
            x = g.path(scope, t, True)
            if x: v = g.val(scope, t); g.both(d, "%s = %s" % (x[0], v[0]), "%s = %s" % (x[0], v[1]))
        elif k < .48 and not (d > 2):
            t = r.choice(["V", "U", "P", "Q", "LP", "TP", "LQ", "W", "LN", "CH", "LV"]); n = g.nm("v"); v = g.val(scope, t)
            e = r.random() < .7
            g.both(d, "%s%s: %s = %s" % ("edit " if e else "", n, OR[t], v[0]), "%s = %s" % (n, v[1]))
            scope.append((n, t, e))
            if e: g.touch(scope, d, n, t)
        elif k < .56:
            t = r.choice(["LP", "LQ", "LN"]); x = g.path(scope, t, True)
            if x:
                v = g.val(scope, ITEM[t]); q = r.random()
                if q < .6: g.both(d, "%s = append(%s, %s)" % (x[0], x[0], v[0]), "%s.append(%s)" % (x[0], v[1]))
                elif q < .8: y = g.val(scope, t); g.both(d, "%s = %s + %s" % (x[0], x[0], y[0]), "%s = %s + %s" % (x[0], x[0], y[1]))
                else:
                    n = g.nm("o"); g.both(d, "%s = append(%s, %s)" % (x[0], x[0], v[0]), "%s.append(%s)" % (x[0], v[1]))
                    g.both(d, "%s = pop(edit %s)" % (n, x[0]), "%s = %s.pop()" % (n, x[0])); g.both(d, 'print_line("{%s or %s}")' % (n, {"LP": "mp(0)", "LQ": "mq(0)", "LN": "0"}[t]), "print(sh(%s, True))" % n)
        elif k < .74 and g.fns: g.call(scope, d)
        elif k < .80 and deep:
            n = g.nm("i"); g.both(d, "loop %s in 0 until 2:" % n, "for %s in range(2):" % n); g.block(scope + [(n, "I", False)], d + 1)
        elif k < .87 and deep:
            t = r.choice(["LP", "LQ", "LU", "LV"]); x = g.path(scope, t)
            if x:
                n = g.nm("e"); g.both(d, "loop %s in %s:" % (n, x[0]), "for %s in C(%s):" % (n, x[0])); g.block(scope + [(n, ITEM[t], False)], d + 1); g.show(d + 1, n)
        elif k < .92 and deep:
            x = g.path(scope, "MP")
            if x and r.random() < .5:
                n = g.nm("z"); g.both(d, "if let some(%s) = %s:" % (n, x[0]), "%s = C(%s)\n%sif %s is not None:" % (n, x[0], "    " * d, n)); g.block(scope + [(n, "P", False)], d + 1); g.show(d + 1, n)
            else:
                x = g.path(scope, "CH")
                if x:
                    n, m = g.nm("z"), g.nm("z"); g.both(d, "choose %s:" % x[0], "_c = C(%s)" % x[0])
                    g.o.append("    " * (d + 1) + "one(%s, _) then" % n); g.p.append("    " * d + "if _c.k == 'one':\n" + "    " * (d + 1) + "%s = _c.v[0]" % n)
                    a = len(g.o); g.block(scope + [(n, "P", False)], d + 1); g.show(d + 1, n)
                    for i in range(a, len(g.o)): g.o[i] = "    " + g.o[i]
                    g.o.append("    " * (d + 1) + "two(%s) then" % m); g.p.append("    " * d + "elif _c.k == 'two':\n" + "    " * (d + 1) + "%s = _c.v[0]" % m)
                    a = len(g.o); g.block(scope + [(m, "LP", False)], d + 1); g.show(d + 1, m)
                    for i in range(a, len(g.o)): g.o[i] = "    " + g.o[i]
                    g.o.append("    " * (d + 1) + "nil then print_line(\"nil\")"); g.p.append("    " * d + "else: print('nil')")
        elif k < .96:   # a lambda holds what was there
            x = g.path(scope, r.choice(["P", "Q", "LP"]))
            if x:
                t = [t for n, t, e in scope if n == x[1]][0]; n = g.nm("g"); q = g.r.choice([y for y in g.paths([(x[1], t, False)], "N", False)] or [(None,)])
                if not q[0]: return
                if any(s in q[0] for s in ["[%s]" % i for i, tt, _ in scope if tt == "I"]): return
                g.both(d, "%s = (a: number): a + %s" % (n, q[0]), ("%s = (lambda a: a + %s)" % (n, q[0])) if x[1] == "kept" else "%s = (lambda %s: lambda a: a + %s)(C(%s))" % (n, x[1], q[0], x[1]))
                for _ in range(2): g.write(scope, d, g.path(scope, "N", True))
                g.both(d, 'print_line("{%s(1)}")' % n, "print(sh(%s(1)))" % n)
        else:
            t = r.choice(["P", "Q", "U", "V"]); x = g.path(scope, t, True)
            if x:
                n = g.nm("w"); q = [y for y in g.paths([(n, t, True)], "N", True)]
                if not q: return
                a = r.choice(q)[0]
                g.both(d, "on(edit %s, (edit %s: %s): %s += 1)" % (x[0], n, t, a), "%s = %s; %s += 1" % (n, x[0], a))
    def parts(g, scope, d):
        "a run of calls that are handed one to three parts of the same value to write in"
        r = g.r; c = [x for x in scope if x[2] and x[1] in ("P", "U", "Q", "W")]
        if not c: return
        n, t, _ = r.choice(c); root = [(n, t, True)]
        for _ in range(r.randint(1, 4)):
            got = []
            for _ in range(r.randint(1, 3)):
                w = r.choice(["LN", "LN", "N", "N", "P", "U", "Q", "V", "LP"])
                ps = [x[0] for x in g.paths(root, w, True) if all(apart(x[0], y[0]) for y in got)]
                if ps: got.append((r.choice(ps), w))
            if not got: continue
            k = "_".join(w for _, w in got); g.helpers.add(tuple(w for _, w in got)); x = r.choice(["1", "50", "7.5"])
            if r.random() < .3 and scope: q = g.path(scope, "N"); x = q[0] if q else x
            g.both(d, "h_%s(%s, %s)" % (k, ", ".join("edit " + a for a, _ in got), x), "%s, = h_%s(%s, %s)" % (", ".join(a for a, _ in got), k, ", ".join("C(%s)" % a for a, _ in got), x))
            if r.random() < .25:
                v = g.nm("m"); g.both(d, "%s = %s" % (v, n), "%s = C(%s)" % (v, n)); scope.append((v, t, False)); g.show(d, v)
    def more(g, scope, d, deep):
        r = g.r; k = r.randint(0, 8)
        T = r.choice(["V", "P", "U", "Q", "LP", "LN", "TP", "CH", "MP", "LV"])
        if k == 0:   # two places change places
            a = g.path(scope, T, True); b = a and g.path(scope, T, True, a[1])
            if b: g.both(d, "(%s, %s) = (%s, %s)" % (a[0], b[0], b[0], a[0]), "%s, %s = C(%s), C(%s)" % (a[0], b[0], b[0], a[0]))
        elif k == 1:  # if as a value
            a = g.path(scope, T, True); c = g.path(scope, "N")
            if a and c: x, y = g.val(scope, T), g.val(scope, T); g.both(d, "%s = if %s > 500 then %s else %s" % (a[0], c[0], x[0], y[0]), "%s = %s if %s > 500 else %s" % (a[0], x[1], c[0], y[1]))
        elif k == 2:  # each over a list, the function writes in a copy
            L = r.choice(["LP", "LU", "LV", "LQ"]); a = g.path(scope, L, True); t = ITEM[L]
            if a:
                e, f = g.nm("e"), g.nm("h"); q = [y for y in g.paths([(f, t, True)], "N", True)]
                if q:
                    q = r.choice(q)[0]; n = g.nm("m")
                    g.both(d, "%s = each(%s, (%s): bump_%s(%s))" % (n, a[0], e, t, e), "%s = [bump_%s(C(%s)) for %s in %s]" % (n, t, e, e, a[0]))
                    g.write(scope, d, g.path(scope, "N", True)); g.show(d, n)
                    if r.random() < .5: g.both(d, "%s = %s" % (a[0], n), "%s = C(%s)" % (a[0], n))
        elif k == 3 and d == 1:  # parallel turns write in their own place
            L = r.choice(["P", "U", "Q", "V"]); v = g.val(scope, L); n, i = g.nm("b"), g.nm("i")
            q = [y for y in g.paths([(n + "[" + i + "]", L, True)], "N", True)]
            if q:
                q = r.choice(q)[0]; n2 = g.nm("m")
                g.both(d, "edit %s = filled(3, %s)" % (n, v[0]), "%s = [C(x) for x in [%s] * 3]" % (n, v[1]))
                keep = r.random() < .5
                if keep: g.both(d, "%s = %s" % (n2, n), "%s = C(%s)" % (n2, n))
                g.both(d, "loop parallel %s in 0 until 3: %s += %s + 1" % (i, q, i), "for %s in range(3): %s += %s + 1" % (i, q, i))
                g.show(d, n)
                if keep: g.show(d, n2)
        elif k == 4:  # what may be missing, or a copy of something else
            L = r.choice(["LP", "LU", "LV", "LQ", "TP", "TQ"]); a = g.path(scope, L); t = ITEM[L]
            if a:
                n = g.nm("v"); w = g.val(scope, t); ix = r.choice(['"a"', '"zz"'] if L[0] == "T" else ["0", "7"]); miss = ix in ('"zz"', "7")
                g.both(d, "edit %s = %s[%s] or %s" % (n, a[0], ix, w[0]), "%s = %s" % (n, w[1] if miss else "C(%s[%s])" % (a[0], ix))); scope.append((n, t, True)); g.touch(scope, d, n, t)
        elif k == 5:  # a function kept in a list, written between
            a = g.path(scope, "P") or g.path(scope, "V")
            if a and a[1] != "kept" and "[i" not in a[0]:
                n = g.nm("g")
                g.both(d, "%s = [(): %s]" % (n, a[0]), "%s = [(lambda _v: lambda: C(_v))(C(%s))]" % (n, a[0]))
                x = [y for y in g.paths(scope, "N", True) if y[1] == a[1]]
                if x: g.write(scope, d, r.choice(x))
                g.both(d, 'print_line("{%s[0]()}")' % n, "print(sh(%s[0]()))" % n)
        elif k == 6:  # a pair of copies
            a = g.path(scope, T); b = g.path(scope, r.choice(["V", "P", "LN"]))
            if a and b:
                n, x, y = g.nm("t"), g.nm("x"), g.nm("y")
                if T == "MP": return
                g.both(d, "%s = (%s, %s)" % (n, a[0], b[0]), "%s = (C(%s), C(%s))" % (n, a[0], b[0]))
                for w in (a, b):
                    z = [y2 for y2 in g.paths(scope, "N", True) if y2[1] == w[1]]
                    if z: g.write(scope, d, r.choice(z))
                g.both(d, "(%s, %s) = %s" % (x, y, n), "%s, %s = C(%s)" % (x, y, n)); g.show(d, x); g.show(d, y); g.show(d, n)
        elif k == 7:  # the same value at two places, then one of them written
            a = g.path(scope, T); b = g.path(scope, T, True)
            if a and b:
                g.both(d, "%s = %s" % (b[0], a[0]), "%s = C(%s)" % (b[0], a[0]))
                z = [y for y in g.paths(scope, r.choice(["N", "LN"]), True) if y[0].startswith(b[0])] or [y for y in g.paths(scope, "N", True) if y[1] == b[1]]
                if z: g.write(scope, d, r.choice(z))
        else:  # a loop that builds from its own old value
            a = g.path(scope, "P", True) or g.path(scope, "V", True)
            n = g.nm("v"); L = "LP" if a and g.typ(scope, a[0]) == "P" else "LV"
            if a:
                i = g.nm("i"); z = [y for y in g.paths(scope, "N", True) if y[0].startswith(a[0])]
                if not z or "[i" in a[0]: return
                g.both(d, "edit %s: %s = []" % (n, OR[L]), "%s = []" % n); g.both(d, "loop %s in 0 until 3:" % i, "for %s in range(3):" % i)
                g.both(d + 1, "%s = append(%s, %s)" % (n, n, a[0]), "%s.append(C(%s))" % (n, a[0])); g.both(d + 1, "%s += %s + 1" % ((r.choice(z)[0], i))); g.show(d, n)
    def touch(g, scope, d, n, t):
        y = [p for p in g.paths([(n, t, True)], "N", True)] or None
        if y: g.write(scope, d, g.r.choice(y))
        else: g.both(d, *g.same(scope, n, t))
    def same(g, scope, n, t):
        v = g.val([x for x in scope if x[0] != n], t, 1); return n + ' = ' + v[0], n + ' = ' + v[1]
    def write(g, scope, d, x):
        if not x: return
        p = x[0]; t = g.typ(scope, p); v = g.val(scope, t)
        if t == "N" and g.r.random() < .4: g.both(d, "%s += 1" % p)
        else: g.both(d, "%s = %s" % (p, v[0]), "%s = %s" % (p, v[1]))
    def typ(g, scope, p):
        toks = re.findall(r'\.\w+|\[[^\]]+\]|^\w+', p); t = [tt for n, tt, e in scope if n == toks[0]]
        t = t[0]
        for k in toks[1:]: t = dict(REC[t])[k[1:]] if k[0] == "." else ITEM[t]
        return t
    def block(g, scope, d):
        scope = list(scope); a = len(g.o)
        for _ in range(g.r.randint(1, 3)): g.stmt(scope, d, d < 3)
        if len(g.o) == a: g.both(d, 'print_line("-")', 'print("-")')
        for n, t, e in scope[:]:
            if n[0] == "v" and any("%s: " % n in l and l.startswith("    " * d) and not l.startswith("    " * (d + 1)) for l in g.o[a:]): g.show(d, n)
    def call(g, scope, d):
        f, ps, ret = g.r.choice(g.fns); o, p, back, used = [], [], [], set()
        for t, e in ps:
            x = None
            if e:
                c = [y for y in g.paths(scope, t, True) if all(apart(y[0], b) for b in back)]
                if not c: return
                near = [y for y in c if y[1] in used]
                if near and g.r.random() < .7: c = near
                rt = g.r.choice(sorted({y[1] for y in c})); x = g.r.choice([y for y in c if y[1] == rt]); used.add(x[1]); o.append("edit " + x[0]); p.append("C(%s)" % x[0]); back.append(x[0])
            else: v = g.val(scope, t); o.append(v[0]); p.append(v[1])
        if "kept" in used and f in g.keeps: return
        n = g.nm("r"); how = g.r.random()
        tgt = None
        if how < .4:
            c = [y for y in g.paths(scope, ret, True) if y[1] not in used and not (y[1] == "kept" and f in g.keeps)]
            if c: tgt = g.r.choice(c)[0]
        if not any(e for _, e in ps) and how > .7 and f not in g.keeps:
            g.both(d, "%s = spawn(%s, %s)" % (n + "j", f, ", ".join(o)), "%s = %s(%s)[0]" % (n + "j", f, ", ".join(p)))
            for _ in range(2): g.write(scope, d, g.path(scope, "N", True))
            g.both(d, "%s = await(%s)" % (n, n + "j"), "%s = %s" % (n, n + "j")); tgt = None
        else: g.both(d, "%s = %s(%s)" % (tgt or n, f, ", ".join(o)), "%s = %s(%s)" % (", ".join(["_r" if tgt else n] + back) + ("," if not back else ""), f, ", ".join(p)))
        if tgt: g.p[-1] += "\n" + "    " * d + "%s = _r" % tgt
        if not tgt:
            scope.append((n, ret, False))
            if g.r.random() < .7: g.write(scope, d, g.path(scope, "N", True))
            g.show(d, n)
    def fn(g):
        r = g.r; f = g.nm("f"); ps = [(r.choice(["LN", "LN", "N", "N", "P", "U"] if len(REC["V"]) == 1 and r.random() < .6 else ["V", "U", "P", "Q", "W", "LP", "Q", "P", "TP", "LN", "LN", "LN", "LV", "N", "N"]), r.random() < .75) for _ in range(r.randint(2, 4))]; ret = r.choice(["V", "U", "P", "Q", "LP", "W", "N"])
        ns = [(g.nm("a"), t, e) for t, e in ps]; k = r.random() < .3
        sc = ns + ([("kept", "W", True)] if k else [])
        if k: g.keeps.add(f)
        g.both(0, "define %s(%s) -> %s:" % (f, ", ".join("%s%s: %s" % ("edit " if e else "", n, OR[t]) for n, t, e in ns), OR[ret]), "def %s(%s):\n    global kept" % (f, ", ".join(n for n, _, _ in ns)))
        own = list(sc); fns = g.fns; g.fns = [x for x in fns if k or x[0] not in g.keeps]
        for n, t, e in ns:
            if e: g.touch(own, 1, n, t)
            elif t not in "NFS" and r.random() < .6:
                v = g.nm("v"); g.both(1, "edit %s = %s" % (v, n), "%s = C(%s)" % (v, n)); own.append((v, t, True)); g.touch(own, 1, v, t); g.show(1, n)
            else: g.show(1, n)
        for _ in range(r.randint(1, 4)): g.stmt(own, 1, True)
        for n, t, e in own:
            if n[0] == "v": g.show(1, n)
        g.fns = fns
        v = g.val(own, ret); g.both(1, v[0], "return (%s,)" % ", ".join([v[1]] + [n for n, t, e in ns if e])); g.both(0, "")
        g.fns.append((f, ps, ret))
    def program(g):
        r = g.r; g.keeps = set()   # the functions that write in the file's own value
        for _ in range(g.r.randint(3, 7)): g.fn()
        g.both(0, "define main():", "def main():\n    global kept"); sc = [("kept", "W", True)]
        for t in ["W", "Q", r.choice(["P", "U"])]:
            n = g.nm("v"); g.both(1, "edit %s = m%s(%d)" % (n, t.lower(), g.c), "%s = m%s(%d)" % (n, t.lower(), g.c)); sc.append((n, t, True)); g.touch(sc, 1, n, t)
        for _ in range(g.r.randint(6, 12)): g.stmt(sc, 1, True)
        for n, t, e in sc:
            if n[0] in "vk": g.show(1, n)
        for hs in sorted(g.helpers):
            ps = ["a%d" % i for i in range(len(hs))]; ol, pl = [], []
            for p, t in zip(ps, hs):
                q = [(t2, x[0]) for t2 in ("N", "LN") for x in g.paths([(p, t, True)], t2, True)]; g.r.shuffle(q)
                for t2, w in q[:g.r.randint(1, 2)]:
                    if t2 == "N": ol.append("%s %s n" % (w, g.r.choice(["+=", "="]))); pl.append(ol[-1])
                    elif g.r.random() < .3: ol.append("%s = append(%s, n)" % (w, w)); pl.append("%s.append(n)" % w)
                    else: ol.append("%s[0] = n" % w); pl.append(ol[-1])
            if not ol: ol.append("%s = %s" % (ps[0], ps[0])); pl.append("pass")
            k = "_".join(hs); g.ho += "define h_%s(%s, n: number):\n    %s\n" % (k, ", ".join("edit %s: %s" % (p, OR[t]) for p, t in zip(ps, hs)), "\n    ".join(ol))
            g.hp += "def h_%s(%s, n):\n    %s\n    return %s,\n" % (k, ", ".join(ps), "\n    ".join(pl), ", ".join(ps))
        for t in "VPUQ":
            q = g.paths([("c", t, True)], "N", True); w = g.r.choice(q)[0] if q else None
            g.ho += "define bump_%s(x: %s) -> %s:\n    edit c = x\n    %s\n    c\n" % (t, t, t, "%s += 1" % w if w else "c = x")
            g.hp += "def bump_%s(c):\n    %s\n    return c\n" % (t, "%s += 1" % w if w else "pass")

LOCK = threading.Lock()   # the types of a program are kept in REC while it is made

def made(seed):
    with LOCK:
        g = G(seed); g.program(); return g

def texts(g, keep):
    return (g.ho + "edit kept: W = mw(1000)\n" + "\n".join(g.o[i] for i in keep) + "\n",
            HEAD_P + g.hp + "kept = mw(1000)\n" + "\n".join(g.p[i] for i in keep) + "\nmain()\n")

def said(g, keep, folder):
    "how it went, what Python said, what Orion said"
    os.makedirs(folder, exist_ok=True); o, p = texts(g, keep)
    for name, text in (("copies.or", o), ("copies.py", p)):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f: f.write(text)
    want = subprocess.run([sys.executable, "copies.py"], cwd=folder, capture_output=True, text=True, encoding="utf-8")
    if want.returncode: return "PYTHON", want.stderr, ""
    try: got = subprocess.run([ORBIT, "run", "copies.or"], cwd=folder, capture_output=True, text=True, encoding="utf-8", timeout=180)
    except subprocess.TimeoutExpired: return "STUCK", want.stdout, ""
    wrong = [l for l in (got.stdout + got.stderr).splitlines() if "ERROR" in l]
    if wrong: return ("right" if all(any(r in l for r in RIGHT) for l in wrong) else "REFUSED"), "", "\n".join(wrong)
    return ("right" if got.stdout == want.stdout else "WRONG"), want.stdout, got.stdout + got.stderr

def less(seed):
    "take lines away, the same in both, while the two still say different things"
    g = made(seed); folder = os.path.join(WORK, "less")
    depth = lambda i: len(g.o[i]) - len(g.o[i].lstrip())
    def bad(keep): return said(g, keep, folder)[0] == "WRONG"
    keep = list(range(len(g.o)))
    if not bad(keep): print("  copies: program %d says the same in both" % seed); return
    size = 16
    while size:
        i = len(keep)
        while i > 0:
            i -= size; j = max(i, 0); end = j + size
            if size == 1:   # a line that opens a block goes with the block
                while end < len(keep) and depth(keep[end]) > depth(keep[j]): end += 1
            if end - j < len(keep) and bad(keep[:j] + keep[end:]): keep = keep[:j] + keep[end:]; i = min(i, len(keep))
        size //= 2
    _, want, got = said(g, keep, folder)
    print("%s\n# --- Python says\n%s\n# --- Orion says\n%s" % (texts(g, keep)[0], want, got))

def main():
    if sys.argv[1:2] == ["--less"]: less(int(sys.argv[2])); return 0
    first, count = int(os.environ.get("SEED", 1)), int(os.environ.get("PROGRAMS", 20)); bad = 0
    def one(seed):
        g = made(seed); return (seed,) + said(g, range(len(g.o)), os.path.join(WORK, str(seed)))
    with ThreadPoolExecutor(min(4, os.cpu_count() or 1)) as pool:
        for seed, how, want, got in pool.map(one, range(first, first + count)):
            if how == "right": continue
            bad += 1; print("  %-8s %d: %s" % (how, seed, (got or want).strip().splitlines()[-1][:200] if how != "WRONG" else ""))
            if how == "WRONG":
                for a, b in zip(want.splitlines() + [""], got.splitlines() + [""]):
                    if a != b: print("    want %s\n    got  %s" % (a[:300], b[:300])); break
    print("  copies: %d programs (seed=%d), %s" % (count, first, "%d findings, kept in dist/.copies" % bad if bad else "nothing found"))
    return 1 if bad else 0

if __name__ == "__main__": sys.exit(main())
