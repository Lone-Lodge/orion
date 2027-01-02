#!/usr/bin/env python3
"""twin.py - programs made by lot, in Orion and in Python, that must say the same.

    python3 tools/twin.py                    # 20 programs, seed 1
    PROGRAMS=500 SEED=7 python3 tools/twin.py
    python3 tools/twin.py --show 7:3         # program 3 of seed 7, both of it
    python3 tools/twin.py --less 7:3:5       # part 5 of it, with only the lines that the fault needs

fuzz.sh damages programs and cannot know what one means, so it never runs them. Here each
program is written twice from the same throw: once in Orion, once in Python, where every value is
copied when it is kept, since that is what Orion promises. Lists in records in tables, lambdas,
parallel loops with calls in them, `edit` through many hands: what a test for each form by itself
does not see. Every program is a right one, so a refusal is a finding too.

Each has parts that do not know of each other. One that goes wrong is run by itself, and both are
kept in dist/.twin: a part that is right alone and wrong in company is a fault of its own kind.
"""
import os, random, re, shutil, struct, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORBIT = os.path.join(ROOT, "dist/orbit.exe")
WORK = os.path.join(ROOT, "dist/.twin")
# What is known and not mended yet, so that it does not hide the rest: WITHOUT="spans kept_pairs truth_lambdas files fractions singles bytes wide effects defers kept_or"
WITHOUT = os.environ.get("WITHOUT", "").split()

# --- What Orion means, said in Python ---

class Rec:
    def __init__(self, kind, **f): self.kind, self.f = kind, f
    def __eq__(self, o): return isinstance(o, Rec) and self.kind == o.kind and self.f == o.f
class Case:
    def __init__(self, name, *v): self.name, self.v = name, list(v)
    def __eq__(self, o): return isinstance(o, Case) and self.name == o.name and self.v == o.v

class Single(float):
    """An `f32`: every step is rounded to what 32 bits hold. A written number beside one goes along."""
    def __new__(cls, x): return float.__new__(cls, struct.unpack("f", struct.pack("f", x))[0])
    def __repr__(self): return next(w for w in ("%.*g" % (n, self) for n in range(1, 10)) if Single(float(w)) == self)
    def __hash__(self): return float.__hash__(self)
for _n in ("add", "sub", "mul", "mod", "truediv"):
    setattr(Single, "__%s__" % _n, lambda a, b, f=getattr(float, "__%s__" % _n): Single(f(a, Single(b))))

def cp(v):
    if isinstance(v, list): return [cp(x) for x in v]
    if isinstance(v, tuple): return tuple(cp(x) for x in v)
    if isinstance(v, dict): return {k: cp(x) for k, x in v.items()}
    if isinstance(v, Rec): return Rec(v.kind, **{k: cp(x) for k, x in v.f.items()})
    if isinstance(v, Case): return Case(v.name, *[cp(x) for x in v.v])
    return v

def show(v, inside=False):
    if v is True or v is False: return "true" if v else "false"
    if isinstance(v, str): return '"%s"' % v.replace("\\", "\\\\").replace('"', '\\"').replace("{", "\\{") if inside else v
    if isinstance(v, int): return str(v)
    if isinstance(v, float): return str(int(v)) if v == int(v) and abs(v) < 1e15 else repr(v)
    if isinstance(v, list): return "[" + ", ".join(show(x, True) for x in v) + "]"
    if isinstance(v, tuple): return "(" + ", ".join(show(x, True) for x in v) + ")"
    if isinstance(v, dict): return "{" + ", ".join(show(k, True) + ": " + show(x, True) for k, x in v.items()) + "}"
    if isinstance(v, Rec): return v.kind + "{" + ", ".join(k + ": " + show(x, True) for k, x in v.f.items()) + "}"
    if isinstance(v, Case): return v.name + ("(" + ", ".join(show(x, True) for x in v.v) + ")" if v.v else "")
    raise TypeError(v)

def span(a, b, by=1, last=False):
    out, i = [], 0
    while (a + i * by < b or last and a + i * by == b) if by > 0 else (a + i * by > b or last and a + i * by == b):
        out.append(a + i * by); i += 1
    return out

def rounded(x):
    import math
    return int(math.floor(abs(x) + 0.5)) * (1 if x >= 0 else -1)

def floored(x):
    import math
    return math.floor(x)

def fold(xs, init, f):
    for x in xs: init = f(init, x)
    return init

def by_key(xs, f): return sorted(xs, key=f)
def some_or(m, d): return m.v[0] if m.name == "some" else d()
def places(xs): return [(i, x) for i, x in enumerate(cp(xs))]
def unique(xs):
    out = []
    for x in xs:
        if x not in out: out.append(x)
    return out

MEANS = dict(Single=Single, Rec=Rec, Case=Case, cp=cp, show=show, span=span, rounded=rounded, floored=floored, fold=fold,
             by_key=by_key, some_or=some_or, places=places, unique=unique)

# --- Programs by lot ---

# Whole numbers of fewer bits: the name, and how a number is made to fit.
NARROW = {"U": ("u8", "% 200"), "I": ("i16", "% 50000 - 25000"), "J": ("u32", "% 4000000000"),
          "K": ("i32", "% 4000000000 - 2000000000"), "Q": ("i64", "* 1")}

def said(t):
    """A type as Orion writes it."""
    if t in ("W", "N"): return "number"
    if t == "S": return "f32"
    if t in NARROW: return NARROW[t][0]
    if t == "T": return "text"
    if t == "B": return "truth"
    k = t[0]
    if k == "L": return "list of " + said(t[1])
    if k == "M": return "table of " + said(t[1])
    if k == "O": return "maybe " + said(t[1])
    if k == "P": return "(%s, %s)" % (said(t[1]), said(t[2]))
    if k == "G": return "Box%d<%s>" % (t[2], said(t[1]))
    if k == "D": return "Two%d<%s, %s>" % (t[3], said(t[1]), said(t[2]))
    if k == "E": return "Way%d<%s, %s>" % (t[3], said(t[1]), said(t[2]))
    return t[1]

class Part:
    """One part: types, functions and a `part_n` that says everything it comes to."""

    def __init__(self, seed, n, skip=()):
        self.r, self.n = random.Random("%s" % seed), n
        self.skip, self.step, self.dead = skip, 0, set()   # what `shorter` leaves out
        self.ours, self.py = [], []          # lines at the edge of the file
        self.recs, self.cases, self.funs, self.edits, self.kept, self.besides, self.effects = {}, {}, [], [], [], [], []
        self.count, self.depth = 0, 0
        self.types()
        self.ours.append("define twice%d given item (x: item, f: function(item) -> item) -> item: f(f(x))" % n)
        # Types and functions that take any type: a `Box` of whole numbers beside one of fractions.
        self.ours += [l.replace("#", str(n)) for l in (
            "type Box#<T>: items: list of T, it: T", "type Two#<A, B>: a: A, b: B",
            "define boxed# given T (x: T) -> Box#<T>: Box#{it: x, items: [x]}",
            "define two# given A, B (a: A, b: B) -> Two#<A, B>: Two#{b: b, a: a}",
            "define turned# given A, B (t: Two#<A, B>) -> Two#<B, A>: Two#{a: t.b, b: t.a}",
            "type Way#<A, B>: one#(A), other#(B), all#(list of Way#<A, B>)",
            "define other_way# given A, B (w: Way#<A, B>) -> Way#<B, A>:", "    choose w:", "        one#(a) then other#(a)",
            "        other#(b) then one#(b)", "        all#(ws) then all#(each(ws, other_way#))",
            "define every# given T, U (b: Box#<T>, f: function(T) -> U) -> list of U: each(b.items + [b.it], f)",
            "define lay# given T (edit b: Box#<T>, x: T):", "    b.items = part(append(b.items, b.it), 0, 5)", "    b.it = x",
            "type Act#<T, U>: f: function(T) -> T, g: function(T, T) -> U, all: list of function(T) -> T, x: T",
            "define acted# given T, U (a: Act#<T, U>) -> U:", "    edit now = a.f(a.x)", "    loop f in a.all: now = f(now)", "    a.g(now, a.x)")]
        for make, n_of in ((self.state, (0, 2)), (self.function, (1, 3)), (self.effect, (0, 2) if "effects" not in WITHOUT else (0, 0)), (self.beside, (0, 2) if "beside" not in WITHOUT else (0, 0)), (self.changer, (0, 2))):
            for _ in range(self.r.randint(*n_of)):
                self.step += 1; gone = self.step in self.skip; at = len(self.ours), len(self.py), len(self.kept)
                make()
                if gone: del self.ours[at[0]:], self.py[at[1]:]; self.dead |= {v[0] for v in self.kept[at[2]:]}
        self.body_of("part_%d" % n, [], None, self.r.randint(6, 12))

    def name(self, of="v"):
        self.count += 1
        return "%s%d_%d" % (of, self.n, self.count)

    def chance(self, p): return self.r.random() < p
    def pick(self, xs): return self.r.choice(xs)

    def types(self):
        for _ in range(self.r.randint(1, 3)):
            k = self.name("Rec")
            self.recs[k] = {"f%d" % i: self.type(2) for i in range(self.r.randint(1, 4))}
            self.ours.append("type %s: %s" % (k, ", ".join("%s: %s" % (f, said(t)) for f, t in self.recs[k].items())))
        for _ in range(self.r.randint(0, 2)):
            k = self.name("Kind")
            cs = {self.name("c"): [self.type(1) for _ in range(self.r.choice([0, 0, 1, 1, 2]))] for _ in range(self.r.randint(2, 4))}
            self.cases[k] = cs
            self.ours.append("type %s: %s" % (k, ", ".join(c + ("(%s)" % ", ".join(map(said, ts)) if ts else "") for c, ts in cs.items())))

    def type(self, deep=2, wide=True):
        # `i64` in a type that holds fractions elsewhere is refused, so it stands only where nothing is generic.
        flat = ["W"] + ["N", "N"] * ("fractions" not in WITHOUT) + ["S"] * ("singles" not in WITHOUT) + list("UUIJ") * ("bytes" not in WITHOUT) + list("KQ" if wide else "K") * ("wide" not in WITHOUT) + ["T", "B"] + [("R", k) for k in self.recs] + [("C", k) for k in self.cases]
        if deep <= 0 or self.chance(0.55): return self.pick(flat)
        k = self.pick("LLLMMOP" + "GDE" * ("generic" not in WITHOUT))
        if k in "PDE": return (k, self.type(deep - 1, False), self.type(deep - 1, False)) + ((self.n,) if k != "P" else ())
        if k == "G": return (k, self.type(deep - 1, False), self.n)
        return (k, self.type(deep - 1, wide and k != "O"))

    def fields(self, t):
        """What lies in a record, `Box` and `Two` among them."""
        return self.recs[t[1]] if t[0] == "R" else {"items": ("L", t[1]), "it": t[1]} if t[0] == "G" else {"a": t[1], "b": t[2]}

    # Expressions: what Orion writes, what Python writes.

    def have(self, t, scope, edit=False):
        return [v for v in scope if v[1] == t and (v[2] or not edit)]

    def reach(self, t, scope):
        """Ways into what is already there: a field, a place."""
        out = []
        for name, vt, _e, py in scope:
            if vt[0] in "RGD":
                for f, ft in self.fields(vt).items():
                    if ft == t: out.append(("%s.%s" % (name, f), "%s.f['%s']" % (py, f)))
        return out

    def whole(self, scope, d):
        r = self.pick(["lit", "var", "var", "len", "add", "sub", "mul", "div", "mod", "if", "call", "round", "get"] + ["byte"] * ("bytes" not in WITHOUT) + ["wide"] * ("wide" not in WITHOUT) if d > 0 else ["lit", "var"])
        if r == "byte": a = self.expr(self.pick("UUIJ"), scope, d - 1); return "(%s as number)" % a[0], a[1]
        # More than 32 bits hold, and then back among the small ones.
        if r == "wide": a = self.expr("Q", scope, d - 1); return "((%s + 3000000000) %% 1009 as number)" % a[0], "((%s + 3000000000) %% 1009)" % a[1]
        if r == "var":
            vs = [(v[0], v[3]) for v in self.have("W", scope)] + self.reach("W", scope)
            if vs: return self.pick(vs)
        if r == "len":
            vs = [v for v in scope if v[1][0] in "LMT"]
            if vs:
                v = self.pick(vs); return "length(%s)" % v[0], "len(%s)" % v[3]
        if r in ("add", "sub"):
            a, b = self.whole(scope, d - 1), self.whole(scope, d - 1); s = "+" if r == "add" else "-"
            return "(%s %s %s)" % (a[0], s, b[0]), "(%s %s %s)" % (a[1], s, b[1])
        if r == "mul":
            a, b = self.whole(scope, d - 1), self.whole(scope, d - 1)
            return "(%s * %s %% 101)" % (a[0], b[0]), "(%s * %s %% 101)" % (a[1], b[1])
        if r in ("div", "mod"):
            a, k = self.whole(scope, d - 1), self.r.randint(2, 9); s = "//" if r == "div" else "%"
            return "(%s %s %d)" % (a[0], s, k), "(%s %s %d)" % (a[1], s, k)
        if r == "if": return self.either("W", scope, d)
        if r == "round":
            a = self.expr("N", scope, d - 1); f = self.pick([("round", "rounded"), ("floor", "floored")])
            return "%s(%s)" % (f[0], a[0]), "%s(%s)" % (f[1], a[1])
        if r in ("call", "get"): 
            x = self.found("W", scope, d)
            if x: return x
        k = self.r.randint(0, 12)
        return str(k), str(k)

    def given(self, t, scope, d):
        """What is put where its type is written: an `i32` may be put where an `i64` is to be."""
        return self.expr("K", scope, d) if t == "Q" and self.chance(0.5) else self.expr(t, scope, d)

    def either(self, t, scope, d):
        c, a, b = self.expr("B", scope, d - 1), self.expr(t, scope, d - 1), self.expr(t, scope, d - 1)
        return "(if %s then %s else %s)" % (c[0], a[0], b[0]), "(%s if %s else %s)" % (a[1], c[1], b[1])

    def found(self, t, scope, d):
        """An answer of this type from a function, a list, a table or a `maybe`."""
        # `or` after a truth or a `maybe` asks that, and not whether the place is there.
        ways, plain = [], t != "B" and t[0] != "O"
        if "kept_or" in WITHOUT: scope = [v for v in scope if v[0][:4] != "kept"]
        ways += [("call", f) for f in self.funs + self.effects if f[2] == t] * 2
        ways += [("acts", None)] if d > 1 and "'Q'" not in repr((t,)) and not {"generic", "acts"} & set(WITHOUT) else []
        ways += [("at", v) for v in scope if v[1] == ("L", t)] if plain else []
        ways += [("key", v) for v in scope if v[1] == ("M", t)] if plain else []
        ways += [("or", v) for v in scope if v[1] == ("O", t)] if plain else []
        ways += [("fold", v) for v in scope if v[1][0] == "L"] if t in ("W", "N", "S") else []
        if not ways: return None
        how, v = self.pick(ways)
        if how == "call":
            args = [self.given(a, scope, d - 1) for a in v[1]]
            if v in self.effects: return "(perform %s(%s))" % (v[3], ", ".join(a[0] for a in args)), "%s(%s)" % (v[0], ", ".join("cp(%s)" % a[1] for a in args))
            return "%s(%s)" % (v[0], ", ".join(a[0] for a in args)), "%s(%s)" % (v[0], ", ".join("cp(%s)" % a[1] for a in args))
        if how == "acts":
            # A type of its own that holds functions of what it is of.
            T, x, y = self.type(1, False), self.name("x"), self.name("y")
            def taking(of, *names):
                e = self.expr(of, [(n, T, False, n) for n in names] + scope, 1)
                e = self.tame(of, e)
                used = ["%s: %s" % (n if inner_uses(e[0], n) else "_" + n, said(T)) for n in names]
                return "(%s) -> %s: %s" % (", ".join(used), said(of), e[0]), "lambda %s: %s" % (", ".join(names), e[1])
            f, g, one, a = taking(T, x), taking(t, x, y), taking(T, x), self.expr(T, scope, 1)
            return ("acted%d(Act%d{f: %s, g: %s, all: [%s], x: %s})" % (self.n, self.n, f[0], g[0], one[0], a[0]),
                    "(lambda f, g, h, a: g(cp(h(f(cp(a)))), cp(a)))(%s, %s, %s, %s)" % (f[1], g[1], one[1], a[1]))
        b = self.expr(t, scope, d - 1)
        if how == "at":
            i = self.whole(scope, 0)
            return "(%s[%s] or %s)" % (v[0], i[0], b[0]), "(%s[%s] if 0 <= %s < len(%s) else %s)" % (v[3], i[1], i[1], v[3], b[1])
        if how == "key":
            k = self.key()
            return '(%s["%s"] or %s)' % (v[0], k, b[0]), '(%s["%s"] if "%s" in %s else %s)' % (v[3], k, k, v[3], b[1])
        if how == "or": return "(%s or %s)" % (v[0], b[0]), "some_or(%s, lambda: %s)" % (v[3], b[1])
        s, x = self.name("s"), self.name("x")
        inner = self.expr(t, [(x, v[1][1], False, x)] + scope, 1)
        init = self.expr(t, scope, 0)
        return ("combine(%s, %s, (%s, %s): (%s + %s) %% 1009)" % (v[0], init[0], s, x, s, inner[0]),
                "fold(%s, %s, lambda %s, %s: (%s + %s) %% 1009)" % (v[3], init[1], s, x, s, inner[1])) if inner_uses(inner[0], x) else b

    def key(self): return self.pick(["a", "b", "å c", "", "k1"])

    def expr(self, t, scope, d=2):
        if t == "W" or t == "N" and "fractions" in WITHOUT: return self.whole(scope, d)
        vs = [(v[0], v[3]) for v in self.have(t, scope)] + self.reach(t, scope)
        if vs and self.chance(0.5 if d > 0 else 0.8): return self.pick(vs)
        if d > 0 and self.chance(0.15): return self.either(t, scope, d)
        if d > 0 and self.chance(0.3):
            x = self.found(t, scope, d)
            if x: return x
        if t == "K" and d > 0 and self.chance(0.3): a = self.expr("Q", scope, d - 1); return "((%s %% 2000000000) as i32)" % a[0], "(%s %% 2000000000)" % a[1]
        if t in NARROW: a = self.whole(scope, d - 1); k, fit = NARROW[t]; return "((%s "  % a[0] + fit + ") as %s)" % k, "(%s " % a[1] + fit + ")"
        if t == "S":
            if d <= 0 or self.chance(0.3):
                k = self.pick(["0.1", "0.7", "3", "0", "1.3", "7.75"]); return "(%s as f32)" % k, "Single(%s)" % k
            k = self.pick(["add", "sub", "mul", "plus", "times", "half", "mod", "from", "from"])
            if k == "from": a = self.expr(self.pick("W" if "fractions" in WITHOUT else "WN"), scope, d - 1); return "(%s as f32)" % a[0], "Single(%s)" % a[1]
            a = self.expr("S", scope, d - 1)
            if k in ("plus", "times", "half", "mod"):
                s, n = {"plus": "+", "times": "*", "half": "/", "mod": "%"}[k], self.pick(["0.3", "3", "2.5", "7"])
                return "(%s %s %s)" % (a[0], s, n), "(%s %s %s)" % (a[1], s, n)
            b = self.expr("S", scope, d - 1)
            if k == "mul": return "(%s * %s %% 101)" % (a[0], b[0]), "(%s * %s %% 101)" % (a[1], b[1])
            s = "+" if k == "add" else "-"
            return "(%s %s %s)" % (a[0], s, b[0]), "(%s %s %s)" % (a[1], s, b[1])
        if t == "N":
            if d <= 0 or self.chance(0.3):
                k = self.pick(["0.5", "1.25", "3", "0", "2.0", "7.75", "1"]); return k, k
            k = self.pick(["add", "sub", "mul", "half", "mod", "min", "max", "abs", "whole", "fdiv"] + ["single"] * ("singles" not in WITHOUT))
            if k == "single": a = self.expr("S", scope, d - 1); return "(%s as number)" % a[0], "float(%s)" % a[1]
            if k == "whole": return self.whole(scope, d - 1)
            a = self.expr("N", scope, d - 1)
            if k == "half": n = self.pick([2, 4, 8]); return "(%s / %d)" % (a[0], n), "(%s / %d)" % (a[1], n)
            if k == "mod": n = self.pick(["3", "2.5", "7"]); return "(%s %% %s)" % (a[0], n), "(%s %% %s)" % (a[1], n)
            if k == "fdiv": n = self.pick(["3", "0.5", "7"]); return "(%s // %s)" % (a[0], n), "(%s // %s)" % (a[1], n)
            if k == "abs": return "abs(%s)" % a[0], "abs(%s)" % a[1]
            b = self.expr("N", scope, d - 1)
            if k in ("min", "max"): return "%s(%s, %s)" % (k, a[0], b[0]), "%s(%s, %s)" % (k, a[1], b[1])
            if k == "mul": return "(%s * %s %% 101)" % (a[0], b[0]), "(%s * %s %% 101)" % (a[1], b[1])
            s = "+" if k == "add" else "-"
            return "(%s %s %s)" % (a[0], s, b[0]), "(%s %s %s)" % (a[1], s, b[1])
        if t == "T":
            if d <= 0 or self.chance(0.3):
                k = self.pick(["a", "bå", "", "x y", "😀z", "A"]); return '"%s"' % k, '"%s"' % k
            k = self.pick(["plus", "hole", "hole", "part", "upper", "as", "replace"])
            if k == "hole":
                u = self.type(1); a = self.expr(u, scope, d - 1)
                if '"' in a[0] or "{" in a[0]: return '"q"', '"q"'
                return 'part("<{%s}>", 0, 24)' % a[0], '("<" + show(%s) + ">")[0:24]' % a[1]
            if k == "as": a = self.expr("N", scope, d - 1); return "((%s) as text)" % a[0], "show(%s)" % a[1]
            a = self.expr("T", scope, d - 1)
            if k == "upper": return "upper(%s)" % a[0], "%s.upper()" % a[1]
            if k == "replace": return 'replace(%s, "a", "bb")' % a[0], '%s.replace("a", "bb")' % a[1]
            if k == "part":
                i, j = sorted((self.r.randint(0, 4), self.r.randint(0, 9)))
                return "part(%s, %d, %d)" % (a[0], i, j), "%s[%d:%d]" % (a[1], i, j)
            b = self.expr("T", scope, d - 1)
            return "part(%s + %s, 0, 24)" % (a[0], b[0]), "(%s + %s)[0:24]" % (a[1], b[1])
        if t == "B":
            if d <= 0: k = self.pick(["true", "false"]); return k, k.capitalize()
            k = self.pick(["and", "or", "not", "less", "less", "is", "is", "has"])
            if k == "not": a = self.expr("B", scope, d - 1); return "(not %s)" % a[0], "(not %s)" % a[1]
            if k in ("and", "or"):
                a, b = self.expr("B", scope, d - 1), self.expr("B", scope, d - 1)
                return "(%s %s %s)" % (a[0], k, b[0]), "(%s %s %s)" % (a[1], k, b[1])
            if k == "has":
                vs = [v for v in scope if v[1][0] in ("L", "M")]
                if vs:
                    v = self.pick(vs)
                    a = self.expr(v[1][1], scope, d - 1) if v[1][0] == "L" else ('"%s"' % self.key(),) * 2
                    return "has(%s, %s)" % (v[0], a[0]), "(%s in %s)" % (a[1], v[3])
            if k == "less":
                u = self.pick("WN" if "singles" in WITHOUT else "WNS"); s = self.pick(["<", "<=", ">", ">="])
                a, b = self.expr(u, scope, d - 1), self.expr(u, scope, d - 1)
                return "(%s %s %s)" % (a[0], s, b[0]), "(%s %s %s)" % (a[1], s, b[1])
            vs = [v for v in scope if v[1][0] != "F"]
            u = self.pick(vs)[1] if vs else "T"
            a, b = self.expr(u, scope, 0 if u[0] in "RCLMOPGDE" else d - 1), self.expr(u, scope, d - 1)
            s = self.pick([("is", "=="), ("is not", "!=")])
            if a[0] == b[0] or not vs: return "true", "True"
            return "(%s %s %s)" % (a[0], s[0], b[0]), "(%s %s %s)" % (a[1], s[1], b[1])
        k = t[0]
        if k == "L":
            ls = [v for v in scope if v[1][0] == "L"]
            if d > 0 and ls and self.chance(0.5):
                v, x = self.pick(ls), self.name("x"); inner = [(x, v[1][1], False, x)] + scope
                how = self.pick(["each", "keep", "part", "plus", "order", "order", "turned", "generic"])
                if how == "each":
                    b = self.expr(t[1], inner, d - 1)
                    if inner_uses(b[0], x): return "each(%s, (%s): %s)" % (v[0], x, b[0]), "[%s for %s in %s]" % (b[1], x, v[3])
                if v[1] == t:
                    if how == "keep":
                        c = self.expr("B", inner, d)
                        if inner_uses(c[0], x): return "keep(%s, (%s): %s)" % (v[0], x, c[0]), "[%s for %s in %s if %s]" % (x, x, v[3], c[1])
                    if how == "order":
                        u = self.pick("WT" if "fractions" in WITHOUT else "WNT"); c = self.expr(u, inner, d)
                        if inner_uses(c[0], x): return "sort_by_key(%s, (%s): %s)" % (v[0], x, c[0]), "by_key(%s, lambda %s: %s)" % (v[3], x, c[1])
                    if how == "turned": return "reversed(%s)" % v[0], "%s[::-1]" % v[3]
                    if how == "generic": return "twice%d(%s, (%s): part(%s, 0, 3))" % (self.n, v[0], x, x), "%s[0:3]" % v[3]
                    if how == "part": return "part(%s, 0, length(%s) // 2)" % (v[0], v[0]), "%s[0:len(%s) // 2]" % (v[3], v[3])
                    if how == "plus":
                        b = self.expr(t, scope, 0); return "part(%s + %s, 0, 6)" % (v[0], b[0]), "(%s + %s)[0:6]" % (v[3], b[1])
            bs = [v for v in scope if v[1][0] == "G"]
            if d > 0 and bs and self.chance(0.4):
                v, x = self.pick(bs), self.name("x"); b = self.expr(t[1], [(x, v[1][1], False, x)] + scope, d - 1)
                if inner_uses(b[0], x): return "every%d(%s, (%s): %s)" % (self.n, v[0], x, b[0]), "[%s for %s in %s.f['items'] + [%s.f['it']]]" % (b[1], x, v[3], v[3])
            if self.chance(0.15):
                a, m = self.expr(t[1], scope, d - 1), self.r.randint(1, 3)
                return "filled(%d, %s)" % (m, a[0]), "(lambda q: [cp(q) for _ in range(%d)])(%s)" % (m, a[1])
            xs = [self.expr(t[1], scope, d - 1) for _ in range(self.r.randint(1, 3))]
            return "[%s]" % ", ".join(x[0] for x in xs), "[%s]" % ", ".join("cp(%s)" % x[1] for x in xs)
        if k == "M":
            ks = self.r.sample(["a", "b", "å c", "", "k1"], self.r.randint(1, 3)); xs = [(q, self.expr(t[1], scope, d - 1)) for q in ks]
            return "{%s}" % ", ".join('"%s": %s' % (q, x[0]) for q, x in xs), "{%s}" % ", ".join('"%s": cp(%s)' % (q, x[1]) for q, x in xs)
        if k == "O":
            if self.chance(0.25): return "none", "Case('none')"
            a = self.expr(t[1], scope, d - 1); return "some(%s)" % a[0], "Case('some', cp(%s))" % a[1]
        if k == "P":
            a, b = self.expr(t[1], scope, d - 1), self.expr(t[2], scope, d - 1)
            return "(%s, %s)" % (a[0], b[0]), "(cp(%s), cp(%s))" % (a[1], b[1])
        if k in "GD" and self.chance(0.6):
            a = self.expr(t[1], scope, d - 1)
            if k == "G": return "boxed%d(%s)" % (self.n, a[0]), "(lambda q: Rec('Box%d', items=[cp(q)], it=cp(q)))(%s)" % (self.n, a[1])
            b = self.expr(t[2], scope, d - 1); both = "Rec('Two%d', a=cp(%s), b=cp(%s))" % (self.n, a[1], b[1])
            if self.chance(0.5): return "two%d(%s, %s)" % (self.n, a[0], b[0]), both
            return "turned%d(two%d(%s, %s))" % (self.n, self.n, b[0], a[0]), "(lambda b, a: Rec('Two%d', a=cp(a), b=cp(b)))(%s, %s)" % (self.n, b[1], a[1])
        if k == "E":
            n = self.n; side = self.pick([1, 1, 2, 2, 3]) if d > 0 else self.pick([1, 2])
            if side == 3:
                ws = [self.expr(t, scope, d - 1) for _ in range(self.r.randint(1, 2))]
                return "all%d([%s])" % (n, ", ".join(w[0] for w in ws)), "Case('all%d', [%s])" % (n, ", ".join("cp(%s)" % w[1] for w in ws))
            a = self.expr(t[side], scope, d - 1); made = "Case('%s%d', cp(%s))" % (("one", "other")[side - 1], n, a[1])
            if self.chance(0.7): return "%s%d(%s)" % (("one", "other")[side - 1], n, a[0]), made
            return "other_way%d(%s%d(%s))" % (n, ("other", "one")[side - 1], n, a[0]), made
        if k in "RGD":
            kind = t[1] if k == "R" else "%s%d" % ("Box" if k == "G" else "Two", self.n)
            fs = [(f, self.given(ft, scope, d - 1)) for f, ft in self.fields(t).items()]
            if k != "R": return "%s{%s}" % (kind, ", ".join("%s: %s" % (f, x[0]) for f, x in fs)), "Rec('%s', %s)" % (kind, ", ".join("%s=cp(%s)" % (f, x[1]) for f, x in fs))
            if vs and len(fs) > 1 and self.chance(0.5):
                v, f = self.pick(vs), self.pick(fs)
                return "%s{..%s, %s: %s}" % (t[1], v[0], f[0], f[1][0]), "Rec('%s', **{**%s.f, '%s': cp(%s)})" % (t[1], v[1], f[0], f[1][1])
            return "%s{%s}" % (t[1], ", ".join("%s: %s" % (f, x[0]) for f, x in fs)), "Rec('%s', %s)" % (t[1], ", ".join("%s=cp(%s)" % (f, x[1]) for f, x in fs))
        c, ts = self.pick(list(self.cases[t[1]].items()))
        xs = [self.expr(u, scope, d - 1) for u in ts]
        return c + ("(%s)" % ", ".join(x[0] for x in xs) if xs else ""), "Case(%s)" % ", ".join(["'%s'" % c] + ["cp(%s)" % x[1] for x in xs])

    def tame(self, t, e):
        """A number that is kept stays small, so that no loop makes it too large."""
        return ("(%s) %% 1009" % e[0], "(%s) %% 1009" % e[1]) if t in ("W", "N", "S") else e

    # Lines. Both languages get the same depth.

    def line(self, out, ours, py):
        pad = "    " * self.depth
        if ours is not None: out[0].append(pad + ours)
        for p in py if isinstance(py, list) else [py]: out[1].append(pad + p)

    def tell(self, out, scope, name="", only=None):
        for v in (only or scope):
            if v[0] not in self.dead: self.line(out, 'print_line("%s {%s}")' % (v[0], v[0]), "print('%s ' + show(%s))" % (v[0], v[3]))

    def let(self, out, scope, t=None, edit=None):
        t, n = t or self.type(3), self.name()
        edit = self.chance(0.6) if edit is None else edit
        wide = t == "Q"
        e = self.tame(t, (self.given if wide else self.expr)(t, scope, 2))
        word = "%s: %s" % (n, said(t)) if wide or self.chance(0.3) or open_ended(e[0]) else n
        self.line(out, "%s%s = %s" % ("edit " if edit else "", word, e[0]), "%s = cp(%s)" % (n, e[1]))
        v = (n, t, edit, n); scope.append(v); return v

    def place(self, v, scope, d=3):
        """A place inside an `edit` name that is sure to be there: how both write it, and its type."""
        name, t, py, guard = v[0], v[1], v[3], []
        while d > 0 and self.chance(0.75):
            d -= 1
            if t[0] in "RGD":
                f, t2 = self.pick(list(self.fields(t).items())); name, py, t = "%s.%s" % (name, f), "%s.f['%s']" % (py, f), t2
            elif t[0] == "L":
                i = self.r.randint(0, 2); guard.append(("length(%s) > %d" % (name, i), "len(%s) > %d" % (py, i)))
                name, py, t = "%s[%d]" % (name, i), "%s[%d]" % (py, i), t[1]
            elif t[0] == "M" and t[1] != "B":
                k = self.key(); guard.append(('has(%s, "%s")' % (name, k), '"%s" in %s' % (k, py)))
                name, py, t = '%s["%s"]' % (name, k), '%s["%s"]' % (py, k), t[1]
            else: break
        return name, t, py, guard

    def block(self, out, scope, size, loop=False):
        mine = list(scope)
        for _ in range(size): self.try_statement(out, mine, loop)
        new = [v for v in mine[len(scope):] if v[0] not in self.dead]
        if new: self.tell(out, mine, only=new)
        else: self.line(out, 'print_line("-")', "print('-')")

    def try_statement(self, out, scope, loop=False):
        self.step += 1; gone = self.step in self.skip; at = len(out[0]), len(out[1]), len(scope)
        self.statement(out, scope, loop)
        if gone: del out[0][at[0]:], out[1][at[1]:]; self.dead |= {v[0] for v in scope[at[2]:]}

    def statement(self, out, scope, loop=False):
        deep = self.depth < 4
        k = self.pick(["let", "let", "set", "set", "set", "grow", "if", "range", "list", "table", "choose", "change", "collect",
                       "parallel", "fun", "swap", "apart", "while", "state", "file", "number", "taken", "iflet", "inside", "pop", "lay", "task", "beside", "beside"] + ["defer"] * (2 * ("defers" not in WITHOUT)) + (["leave"] if loop else []))
        edits = [v for v in scope if v[2] and v[1][0] != "F"]
        if k == "state" and self.kept:
            edits = [v for v in scope if v[0] in [q[0] for q in self.kept]]; k = "set"
        if k == "set" and edits:
            v = self.pick(edits); name, t, py, guard = self.place(v, scope)
            e = self.tame(t, self.given(t, scope, 2))
            if guard:
                self.line(out, "if %s:" % " and ".join(g[0] for g in guard), "if %s:" % " and ".join(g[1] for g in guard)); self.depth += 1
            if t in ("W", "N", "S") and self.chance(0.4):
                s, q = self.pick(["+", "-"]), self.expr(t, scope, 1)
                self.line(out, "%s %s= (%s) %% 64" % (name, s, q[0]), "%s %s= (%s) %% 64" % (py, s, q[1]))
            else: self.line(out, "%s = %s" % (name, e[0]), "%s = cp(%s)" % (py, e[1]))
            if guard: self.depth -= 1
            return
        if k == "grow" and edits:
            v = self.pick(edits); name, t, py, guard = self.place(v, scope, 2)
            if t[0] == "L":
                e = self.tame(t[1], self.expr(t[1], scope, 2)); guard.append(("length(%s) < 8" % name, "len(%s) < 8" % py))
                self.line(out, "if %s: %s = append(%s, %s)" % (" and ".join(g[0] for g in guard), name, name, e[0]),
                          "if %s: %s.append(cp(%s))" % (" and ".join(g[1] for g in guard), py, e[1])); return
            if t[0] == "M" and not guard:
                e, q = self.tame(t[1], self.expr(t[1], scope, 2)), self.key()
                self.line(out, '%s["%s"] = %s' % (name, q, e[0]), '%s["%s"] = cp(%s)' % (py, q, e[1])); return
        if k == "if" and deep:
            c = self.expr("B", scope, 2)
            self.line(out, "if %s:" % c[0], "if %s:" % c[1]); self.depth += 1; self.block(out, scope, self.r.randint(1, 3), loop); self.depth -= 1
            if self.chance(0.5): self.line(out, "else:", "else:"); self.depth += 1; self.block(out, scope, self.r.randint(1, 2), loop); self.depth -= 1
            return
        if k == "leave" and loop:
            c, w = self.expr("B", scope, 1), self.pick(["break", "continue"])
            self.line(out, "if %s: %s" % (c[0], w), "if %s: %s" % (c[1], w)); return
        if k == "range" and deep:
            x = self.name("i"); whole = self.chance(0.6) or "spans" in WITHOUT
            if whole: a, b, s = self.r.randint(0, 3), self.r.randint(0, 6), self.pick([1, 1, 2])
            else: a, b, s = self.pick([0, 0.25, 0.5, 1]), self.pick([1, 2, 2.5]), self.pick([1, 0.5, 0.75])
            if self.chance(0.2): a, b, s = b, a, -s
            last = self.chance(0.4)
            self.line(out, "loop %s in %s %s %s%s:" % (x, a, "to" if last else "until", b, "" if s == 1 else " by %s" % s),
                      "for %s in span(%s, %s, %s, %s):" % (x, a, b, s, last))
            self.depth += 1; self.tell(out, scope, only=[(x, "N", False, x)])
            self.block(out, scope + [(x, "W" if whole else "N", False, x)], self.r.randint(1, 3), True); self.depth -= 1; return
        if k in ("list", "table") and deep:
            vs = [v for v in scope if v[1][0] == ("L" if k == "list" else "M")]
            if vs:
                v, x, i = self.pick(vs), self.name("x"), self.name("i"); new = [(x, v[1][1], False, x), (i, "W" if k == "list" else "T", False, i)]
                if k == "list" and self.chance(0.5): self.line(out, "loop %s in %s:" % (x, v[0]), "for %s in cp(%s):" % (x, v[3])); new = new[:1]
                else: self.line(out, "loop %s, %s in %s:" % (i, x, v[0]), "for %s, %s in %s:" % (i, x, "places(%s)" % v[3] if k == "list" else "cp(%s).items()" % v[3]))
                self.depth += 1; self.tell(out, scope, only=new); self.block(out, scope + new, self.r.randint(1, 3), True); self.depth -= 1; return
        if k == "while" and deep:
            v = self.name("n"); m = self.r.randint(1, 4)
            self.line(out, "edit %s = 0" % v, "%s = 0" % v); self.line(out, "loop while %s < %d:" % (v, m), "while %s < %d:" % (v, m))
            self.depth += 1; self.line(out, "%s += 1" % v, "%s += 1" % v); self.block(out, scope + [(v, "W", False, v)], self.r.randint(1, 2), True); self.depth -= 1; return
        if k == "defer" and deep and edits:
            # What is put off is done on every way out of the turn, the last first, and reads what the names hold then.
            i, n, inner, late = self.name("i"), self.r.randint(1, 3), ([], []), [self.pick(edits) for _ in range(self.r.randint(1, 2))]
            self.line(out, "loop %s in 0 until %d:" % (i, n), "for %s in range(%d):" % (i, n)); self.depth += 1
            for v in late: self.line(out, 'defer print_line("late %s {%s}")' % (v[0], v[0]), [])
            self.block(inner, scope + [(i, "W", False, i)], self.r.randint(1, 3), True); self.depth -= 1
            pad = "    " * (self.depth + 1); out[0].extend(inner[0]); body = inner[1]
            for v in reversed(late): body = [pad + "try:"] + ["    " + q for q in body] + [pad + "finally: print('late %s ' + show(%s))" % (v[0], v[3])]
            out[1].extend(body); return
        if k == "choose" and deep:
            vs = [v for v in scope if v[1][0] in ("C", "O", "E")]
            if vs: return self.choose(out, scope, self.pick(vs), loop)
        if k == "collect":
            vs = [v for v in scope if v[1][0] == "L"]
            if vs:
                v, x, n, t = self.pick(vs), self.name("x"), self.name(), self.type(1); inner = scope + [(x, v[1][1], False, x)]
                e = self.tame(t, self.expr(t, inner, 2)); c = self.expr("B", inner, 1) if self.chance(0.4) else None
                if inner_uses(e[0] + (c[0] if c else ""), x):
                    self.line(out, "edit %s: list of %s = loop %s in %s%s collect %s" % (n, said(t), x, v[0], " where " + c[0] if c else "", e[0]),
                              "%s = [cp(%s) for %s in %s%s]" % (n, e[1], x, v[3], " if " + c[1] if c else ""))
                    scope.append((n, ("L", t), True, n)); return
        if k == "parallel" and self.depth <= 2:
            fs = [f for f in self.funs if f[1] and f[1][0] == "W"]
            if fs:
                f, n, i = self.pick(fs), self.name(), self.name("i")
                args = [self.expr(a, [v for v in scope if v[0] not in [q[0] for q in self.kept]], 0) for a in f[1][1:]]
                b = self.expr(f[2], scope, 0)
                self.line(out, "edit %s: list of %s = filled(40, %s)" % (n, said(f[2]), b[0]), "%s = [cp(%s) for _ in range(40)]" % (n, b[1]))
                self.line(out, "loop parallel %s in 0 until 40: %s[%s] = %s(%s)" % (i, n, i, f[0], ", ".join([i] + [a[0] for a in args])),
                          "for %s in range(40): %s[%s] = cp(%s(%s))" % (i, n, i, f[0], ", ".join([i] + [a[1] for a in args])))
                self.line(out, "%s = unique(%s)" % (n, n), "%s = unique(%s)" % (n, n))
                self.line(out, "%s = part(%s, 0, 5)" % (n, n), "%s = %s[0:5]" % (n, n))
                scope.append((n, ("L", f[2]), True, n)); return
        if k == "pop" and edits:
            v = self.pick(edits); name, t, py, guard = self.place(v, scope)
            if t[0] == "L" and not guard:
                n = self.name(); self.line(out, "%s = pop(edit %s)" % (n, name), "%s = Case('some', %s.pop()) if %s else Case('none')" % (n, py, py))
                scope.append((n, ("O", t[1]), False, n)); return
        if k == "lay":
            vs = [v for v in edits if v[1][0] == "G"]
            if vs:
                v = self.pick(vs); e = self.tame(v[1][1], self.expr(v[1][1], scope, 1))
                self.line(out, "lay%d(edit %s, %s)" % (self.n, v[0], e[0]), ["_r = cp(%s)" % e[1], "%s.f['items'] = (%s.f['items'] + [%s.f['it']])[0:5]" % ((v[3],) * 3), "%s.f['it'] = _r" % v[3]]); return
        if k == "task" and self.depth <= 2:
            fs = [f for f in self.funs if len(f[1]) == 1]
            if fs:
                f, n = self.pick(fs), self.name(); a = self.expr(f[1][0], scope, 1)
                self.line(out, "%s = await(spawn(%s, %s))" % (n, f[0], a[0]), "%s = cp(%s(cp(%s)))" % (n, f[0], a[1]))
                scope.append((n, f[2], False, n)); return
        if k == "fun":
            n, x = self.name("g"), self.name("x"); a, t = self.type(1), self.type(1)
            if t == "B" and "truth_lambdas" in WITHOUT: t = "W"
            e = self.tame(t, self.expr(t, scope + [(x, a, False, x)], 2))
            if inner_uses(e[0], x):
                caught = [v for v in scope if inner_uses(e[1], v[3])]
                # A lambda has the names as they were when it was written, and the file's own as they are.
                caught = [v for v in caught if v[0] not in [q[0] for q in self.kept]]
                self.line(out, "%s = (%s: %s)%s: %s" % (n, x, said(a), " -> " + said(t) if open_ended(e[0]) else "", e[0]), "%s = lambda %s: %s" % (n, ", ".join([x] + ["%s=cp(%s)" % (v[3], v[3]) for v in caught]), e[1]))
                arg = self.expr(a, scope, 1); self.line(out, "%s = %s(%s)" % (n + "a", n, arg[0]), "%s = cp(%s(%s))" % (n + "a", n, arg[1]))
                scope.append((n + "a", t, False, n + "a")); self.later = (n, a); return
        if k == "swap":
            for v in edits:
                two = [w for w in edits if w[1] == v[1] and w[0] != v[0] and v[0][0] == w[0][0] == "v"]
                if two:
                    w = self.pick(two); self.line(out, "%s, %s = %s, %s" % (v[0], w[0], w[0], v[0]), "%s, %s = cp(%s), cp(%s)" % (v[3], w[3], w[3], v[3])); return
        if k == "apart":
            vs = [v for v in scope if v[1][0] == "P"]
            if vs:
                v, a, b = self.pick(vs), self.name(), self.name(); ed = self.chance(0.5)
                self.line(out, "%s%s, %s = %s" % ("edit " if ed else "", a, b, v[0]), "%s, %s = cp(%s)" % (a, b, v[3]))
                scope += [(a, v[1][1], ed, a), (b, v[1][2], ed, b)]; return
        if k == "file" and "files" not in WITHOUT:
            vs = [v for v in scope if v[1][0] == "R"]
            if vs:
                v, n = self.pick(vs), self.name(); w = self.pick(["write_json", "pack"])
                self.line(out, "edit %s = (%s(%s) as result %s) or %s" % (n, w, v[0], said(v[1]), self.expr(v[1], [], 2)[0]), "%s = cp(%s)" % (n, v[3]))
                scope.append((n, v[1], True, n)); return
        if k == "number" and deep:
            e = self.expr("W", scope, 2); n = self.name("c"); a, b = self.r.randint(0, 3), self.r.randint(4, 8); x = self.name("p")
            self.line(out, "choose (%s) %% 20:" % e[0], "%s = (%s) %% 20" % (n, e[1]))
            arms = [("%d to %d" % (a, b), "%d <= %s <= %d" % (a, n, b)), ("%d | 11" % (b + 1), "%s in (%d, 11)" % (n, b + 1)), ("%s if %s > 15" % (x, x), "%s > 15" % n), ("_", "True")]
            for i, (ours, py) in enumerate(arms):
                # Python has one step less here too.
                hold = ([], []); self.depth += 2; self.block(hold, scope, 1, loop); self.depth -= 2
                out[0].append("    " * (self.depth + 1) + ours + " then:"); out[0].extend(hold[0])
                out[1].append("    " * self.depth + "%s %s:" % ("elif" if i else "if", py)); out[1].extend(l[4:] for l in hold[1])
            return
        if k == "taken" and deep:
            vs = [v for v in scope if v[1][0] == "L"]
            if vs:
                v, a, b = self.pick(vs), self.name("p"), self.name("p"); n = self.name("c"); two = self.chance(0.5)
                self.line(out, "choose %s:" % v[0], "%s = cp(%s)" % (n, v[3]))
                new = [(a, v[1][1], False, a), (b, v[1][1] if two else v[1], False, b)]
                hold = ([], []); self.depth += 2
                self.line(hold, None, ["%s = %s[0]" % (a, n), "%s = %s" % (b, n + "[1]" if two else n + "[1:]")]); self.tell(hold, scope, only=new)
                self.block(hold, scope + new, self.r.randint(1, 2), loop); self.depth -= 2
                out[0].append("    " * (self.depth + 1) + ("[%s, %s] then:" if two else "[%s, ..%s] then:") % (a, b)); out[0].extend(hold[0])
                out[0].append("    " * (self.depth + 1) + '_ then print_line("none")')
                out[1].append("    " * self.depth + ("if len(%s) == 2:" if two else "if %s:") % n); out[1].extend(l[4:] for l in hold[1])
                out[1].append("    " * self.depth + "else: print('none')"); return
        if k == "iflet" and deep:
            vs = [v for v in scope if v[1][0] == "O"]
            if vs:
                v, a, n = self.pick(vs), self.name("p"), self.name("c"); new = [(a, v[1][1], False, a)]
                self.line(out, "if let some(%s) = %s:" % (a, v[0]), ["%s = cp(%s)" % (n, v[3]), "if %s.name == 'some':" % n]); self.depth += 1
                self.line(out, None, "%s = %s.v[0]" % (a, n)); self.tell(out, scope, only=new); self.block(out, scope + new, self.r.randint(1, 2), loop); self.depth -= 1; return
        if k == "inside" and self.edits and edits:
            # `edit` handed a place inside a value.
            f, v = self.pick(self.edits), self.pick(edits); name, t, py, guard = self.place(v, scope)
            if t == f[3] and guard and v[0] not in [q[0] for q in self.kept]:
                args = [self.expr(a, scope, 1) for a in f[1]]
                self.line(out, "if %s:" % " and ".join(g[0] for g in guard), "if %s:" % " and ".join(g[1] for g in guard)); self.depth += 1
                self.line(out, "_ = %s(edit %s%s)" % (f[0], name, "".join(", " + a[0] for a in args)), ["_r, _v = %s(cp(%s)%s)" % (f[0], py, "".join(", cp(%s)" % a[1] for a in args)), "%s = _v" % py])
                self.depth -= 1; return
        if k == "beside" and self.besides:
            # A copy made before, or the whole that it lies in, is not to know of it.
            f = self.pick(self.besides); t = self.pick([f[1], ("R", f[5])]); vs = [v for v in edits if v[1] == t and v[0] not in [q[0] for q in self.kept]]
            if not vs: vs = [self.let(out, scope, t, True)]
            v, n = self.pick(vs), self.name(); (n1, p1, _), (n2, p2, _) = f[2], f[3]; whole = self.chance(0.4)
            self.line(out, "%s = %s" % (n, "[%s]" % v[0] if whole else v[0]), "%s = cp(%s)" % (n, "[%s]" % v[3] if whole else v[3]))
            if t != f[1]:
                if self.chance(0.5): self.line(out, "%s.s = append(%s.s, 1)" % (v[0], v[0]), "%s.f['s'].append(1)" % v[3])
                self.line(out, "%s(edit %s.m)" % (f[4], v[0]), "%s.f['m'] = %s(cp(%s.f['m']))" % (v[3], f[4], v[3]))
            else: self.line(out, "%s(edit %s%s, edit %s%s)" % (f[0], v[0], n1, v[0], n2), "%s%s, %s%s = %s(cp(%s%s), cp(%s%s))" % (v[3], p1, v[3], p2, f[0], v[3], p1, v[3], p2))
            new = (n, ("L", t) if whole else t, False, n); self.tell(out, scope, only=[new, v]); scope.append(new); return
        if k == "change" and self.edits:
            f = self.pick(self.edits); vs = [v for v in edits if v[1] == f[3]]
            if vs:
                v = self.pick(vs); args = [self.expr(a, scope, 1) for a in f[1]]; n = self.name()
                self.line(out, "%s = %s(edit %s%s)" % (n, f[0], v[0], "".join(", " + a[0] for a in args)),
                          ["_r, _v = %s(cp(%s)%s)" % (f[0], v[3], "".join(", cp(%s)" % a[1] for a in args)), "%s = _v" % v[3], "%s = _r" % n])
                scope.append((n, f[2], False, n)); return
        self.let(out, scope)

    def choose(self, out, scope, v, loop):
        n = self.n
        cases = self.cases[v[1][1]] if v[1][0] == "C" else {"one%d" % n: [v[1][1]], "other%d" % n: [v[1][2]], "all%d" % n: [("L", v[1])]} if v[1][0] == "E" else {"some": [v[1][1]], "none": []}
        self.line(out, "choose %s:" % v[0], "_c = cp(%s)" % v[3]); self.depth += 1
        names = list(cases); self.r.shuffle(names); rest = len(names) > 2 and self.chance(0.3); first = True
        for c in names[:-1] if rest else names:
            xs = [(self.name("p"), t) for t in cases[c]]
            out[0].append("    " * self.depth + c + ("(%s)" % ", ".join(x for x, _ in xs) if xs else "") + " then:")
            out[1].append("    " * (self.depth - 1) + "%s _c.name == '%s':" % ("if" if first else "elif", c)); first = False
            # Python has one step less: a line that holds no more than the step.
            mine = [(x, t, False, x) for x, t in xs]
            self.depth += 1
            hold = ([], [])
            for i, (x, _) in enumerate(xs): self.line(hold, None, "%s = _c.v[%d]" % (x, i))
            if mine: self.tell(hold, scope, only=mine)
            self.block(hold, scope + mine, self.r.randint(1, 2), loop)
            out[0].extend(hold[0]); out[1].extend(l[4:] for l in hold[1]); self.depth -= 1
        if rest:
            out[0].append("    " * self.depth + '_ then print_line("rest")'); out[1].append("    " * (self.depth - 1) + "else: print('rest')")
        self.depth -= 1

    # Functions.

    def state(self):
        t, n = self.type(2), self.name("kept")
        if t[0] == "P" and "kept_pairs" in WITHOUT: t = t[1]
        e = self.expr(t, [], 2)
        self.ours.append("edit %s: %s = %s" % (n, said(t), e[0])); self.py.append("%s = %s" % (n, e[1]))
        self.kept.append((n, t, True, n))

    def function(self):
        """One that only answers, so that a parallel loop may call it."""
        n = self.name("f"); ps = [(self.name("a"), self.type(2)) for _ in range(self.r.randint(1, 3))]
        if self.chance(0.5): ps[0] = (ps[0][0], "W")
        t = self.type(2); scope = [(p, pt, False, p) for p, pt in ps]; self.depth = 1; out = ([], [])
        for _ in range(self.r.randint(0, 3)):
            kind = self.pick(["let", "early", "loop"])
            if kind == "let": self.let(out, scope)
            elif kind == "early":
                c, e = self.expr("B", scope, 2), self.expr(t, scope, 1); self.line(out, "if %s: return %s" % (c[0], e[0]), "if %s: return %s" % (c[1], e[1]))
            else:
                v = self.let(out, scope, self.type(1), True); i = self.name("i"); e = self.tame(v[1], self.expr(v[1], scope + [(i, "W", False, i)], 2))
                self.line(out, "loop %s in 0 until 3:" % i, "for %s in range(3):" % i); self.depth += 1
                self.line(out, "if %s is not 1: %s = %s" % (i, v[0], e[0]), "if %s != 1: %s = cp(%s)" % (i, v[3], e[1])); self.depth -= 1
        e = self.tame(t, self.expr(t, scope, 2)); self.line(out, e[0], "return cp(%s)" % e[1])
        # A name that nobody reads is refused, and here nobody knows: so each is read in a line that does nothing.
        idle = [v[0] for v in scope]
        self.ours.append("define %s(%s) -> %s:" % (n, ", ".join("%s: %s" % (p, said(q)) for p, q in ps), said(t)))
        self.ours += out[0][:-1] + ["    _ = %s" % v for v in idle] + out[0][-1:]
        self.py += ["def %s(%s):" % (n, ", ".join(p for p, _ in ps))] + out[1]
        self.funs.append((n, [q for _, q in ps], t)); self.depth = 0

    def effect(self):
        """What a part may ask for, and the handler that answers and counts how often it was asked."""
        self.function(); n, ps, t = self.funs.pop()
        names = [self.name("p") for _ in ps]; E, many = self.name("E"), self.name("kept")
        self.ours += ["effect %s:" % E, "    ask: function(%s) -> %s" % (", ".join("%s: %s" % (p, said(q)) for p, q in zip(names, ps)), said(t)), "edit %s: number = 0" % many,
                      "handle %s.ask(%s) -> %s:" % (E, ", ".join("%s: %s" % (p, said(q)) for p, q in zip(names, ps)), said(t)),
                      "    %s += 1" % many, "    resume(%s(%s))" % (n, ", ".join(names))]
        self.py += ["%s = 0" % many, "def %s(%s):" % (E, ", ".join(names)), "    global %s" % many, "    %s += 1" % many, "    return %s(%s)" % (n, ", ".join("cp(%s)" % p for p in names))]
        self.kept.append((many, "W", True, many)); self.effects.append((E, ps, t, E + ".ask"))

    def changer(self):
        """One that changes what it is handed, and the file's own."""
        n, what, t = self.name("h"), self.type(2), self.type(1); p = self.name("e"); ps = [(self.name("a"), self.type(1)) for _ in range(self.r.randint(0, 2))]
        self.body_of(n, [(p, what, True, p)] + [(a, q, False, a) for a, q in ps], t, self.r.randint(1, 4))
        self.edits.append((n, [q for _, q in ps], t, what))

    def ways_in(self, t, deep=2):
        """Every place in a record that is always there: `.a`, `.a.xs`."""
        out = []
        for f, t2 in self.fields(t).items() if t[0] in "RGD" else []:
            out.append((".%s" % f, ".f['%s']" % f, t2))
            if deep > 1: out += [(".%s%s" % (f, o), ".f['%s']%s" % (f, q), t3) for o, q, t3 in self.ways_in(t2, deep - 1)]
        return out

    def beside(self):
        """One that changes two places of one record in the same call."""
        t = ("R", self.pick(list(self.recs))); ways = self.ways_in(t)
        two = [(a, b) for a in ways for b in ways if a[0] != b[0] and not (a[0] + ".").startswith(b[0] + ".") and not (b[0] + ".").startswith(a[0] + ".")]
        if not two: return
        a, b = self.pick(two); n, p, q = self.name("h"), self.name("e"), self.name("e")
        self.body_of(n, [(p, a[2], True, p), (q, b[2], True, q)], None, self.r.randint(1, 4)); self.py.append("    return %s, %s" % (p, q))
        # Another part of it is written first, in a call of its own.
        c = self.pick([w for w in ways if w[2] not in ("W", "N", "S", "B", "T")] or ways); first, p = self.name("h"), self.name("e")
        self.body_of(first, [(p, c[2], True, p)], None, self.r.randint(1, 2)); self.py.append("    return %s" % p)
        on = self.name("h"); self.ours += ["define %s(edit y: %s):" % (on, said(t)), "    %s(edit y%s)" % (first, c[0]), "    %s(edit y%s, edit y%s)" % (n, a[0], b[0])]
        self.py += ["def %s(y):" % on, "    y%s = %s(cp(y%s))" % (c[1], first, c[1]), "    y%s, y%s = %s(cp(y%s), cp(y%s))" % (a[1], b[1], n, a[1], b[1]), "    return y"]
        # The record it is done to lies in another, beside what has a list of its own.
        k = self.name("Rec"); self.recs[k] = {"m": t, "s": ("L", "W"), "o": self.type(1)}
        self.ours.append("type %s: %s" % (k, ", ".join("%s: %s" % (f, said(q)) for f, q in self.recs[k].items())))
        self.besides.append((n, t, a, b, on, k))

    def body_of(self, n, params, answers, size):
        out, scope, self.depth = ([], []), list(params) + self.kept, 1
        if params: self.tell(out, scope, only=params)
        else: self.try_statement(out, scope); self.try_statement(out, scope)
        for _ in range(size): self.try_statement(out, scope)
        self.tell(out, scope)
        if answers: e = self.tame(answers, self.expr(answers, scope, 2)); self.line(out, e[0], "return cp(%s), %s" % (e[1], params[0][0]))
        head = ", ".join(("edit %s: %s" if v[2] else "%s: %s") % (v[0], said(v[1])) for v in params)
        self.ours += ["define %s(%s)%s:" % (n, head, " -> " + said(answers) if answers else "")] + out[0]
        self.py += ["def %s(%s):" % (n, ", ".join(v[0] for v in params))] + ["    global " + ", ".join(v[0] for v in self.kept)] * bool(self.kept) + out[1]
        self.depth = 0

def inner_uses(text, name): return re.search(r"\b%s\b" % name, text) is not None
def open_ended(text): return text in ("none", "[]", "{}") or "none" in text or re.search(r"\b(one|other|all|other_way)\d+\(", text) is not None

def whole_of(parts):
    ours = "\n".join("\n".join(p.ours) for p in parts) + "\n\ndefine main():\n" + "\n".join('    print_line("== %d")\n    part_%d()' % (p.n, p.n) for p in parts) + "\n"
    py = "\n".join("\n".join(p.py) for p in parts) + "\n" + "\n".join("print('== %d')\npart_%d()" % (p.n, p.n) for p in parts) + "\n"
    return ours, py

def python_says(py):
    out = []
    exec(compile(py, "twin", "exec"), dict(MEANS, print=out.append))
    return "\n".join(out)

def orion_says(ours, name):
    path = os.path.join(WORK, name, "twin.or"); os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f: f.write(ours)
    made = subprocess.run([ORBIT, "build", "twin.or"], cwd=os.path.dirname(path), capture_output=True, text=True, timeout=300)
    exe = os.path.join(os.path.dirname(path), "twin" + (".exe" if os.name == "nt" else ""))
    if made.returncode or not os.path.exists(exe):
        said_so = made.stdout + made.stderr
        return "REFUSED", "\n".join(l for l in said_so.splitlines() if "ERROR" in l or "error:" in l) or said_so[-400:]
    ran = subprocess.run([exe], capture_output=True, text=True, encoding="utf-8", timeout=60)
    os.remove(exe)
    return ("STOPPED" if ran.returncode else "RAN"), ran.stdout + (ran.stderr if ran.returncode else "")

def by_part(text):
    out, now = {}, None
    for l in text.splitlines():
        if l.startswith("== "): now = int(l[3:]); out[now] = []
        elif now is not None: out[now].append(l)
    return out

def judge(ours, py, name):
    """None when they agree, else what is wrong and in which part."""
    want = python_says(py); how, got = orion_says(ours, name)
    if how == "REFUSED": return how, None, got.splitlines()[0][:300] if got else "said nothing"
    # A fraction that is nothing keeps its sign here and there, which means nothing.
    a, b = (by_part(re.sub(r"-0(?![\w.])", "0", t)) for t in (want, got))
    for n in a:
        x, y = a[n], b.get(n, [])
        if x != y:
            i = next((i for i in range(min(len(x), len(y))) if x[i] != y[i]), min(len(x), len(y)))
            return (how if how == "STOPPED" else "WRONG"), n, "want `%s`, got `%s`" % ("".join(x[i:i + 1])[:120], "".join(y[i:i + 1])[:160])
    return None if how == "RAN" else (how, None, got[-200:])

def kind_of(bad):
    """What two findings have in common when they are the same fault, more or less."""
    return None if not bad else bad[0] if bad[0] != "REFUSED" else re.sub(r"`[^`]*`|[\d_]+", "#", bad[2].split(" - ", 1)[-1])

def shorter(seed, k, n):
    """The part with every line left out that the fault does not need."""
    throw, tag = "%d:%d:%d" % (seed, k, n), "%d_%d_less" % (seed, k)
    made = lambda skip: whole_of([Part(throw, n, skip)])
    def still(skip, name):
        try: return kind_of(judge(*made(skip), name)) == want
        except (NameError, KeyError, SyntaxError, subprocess.TimeoutExpired): return False
    want, skip, steps = kind_of(judge(*made(()), tag)), set(), Part(throw, n).step
    size = max(1, steps // 4)
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        while True:
            left = [i for i in range(steps, 0, -1) if i not in skip]
            tries = [skip | set(left[i:i + size]) for i in range(0, len(left), size)]
            fit = [t for t, yes in zip(tries, pool.map(lambda q: still(q[1], "%s%d" % (tag, q[0])), enumerate(tries))) if yes]
            if fit:
                every = set().union(*fit); skip = every if still(every, tag) else fit[0]
            elif size == 1: break
            else: size = max(1, size // 2)
    return made(skip)

def one(seed, k, size):
    parts = [Part("%d:%d:%d" % (seed, k, n), n) for n in range(size)]
    tag, found = "%d_%d" % (seed, k), []
    ours, py = whole_of(parts); bad = judge(ours, py, tag)
    if not bad: shutil.rmtree(os.path.join(WORK, tag)); return []
    for p in parts:
        mine = whole_of([p]); alone = judge(*mine, "%s_part%d" % (tag, p.n))
        if not alone: shutil.rmtree(os.path.join(WORK, "%s_part%d" % (tag, p.n)))
        if alone: found.append("%-8s %s part %d: %s" % (alone[0], tag, p.n, alone[2]))
    return found or ["%-8s %s only in company, part %s: %s" % (bad[0], tag, bad[1], bad[2])]

def main():
    size = int(os.environ.get("PARTS", 8))
    if len(sys.argv) > 2 and sys.argv[1] == "--show":
        seed, k = map(int, sys.argv[2].split(":")); print("\n# ---\n".join(whole_of([Part("%d:%d:%d" % (seed, k, n), n) for n in range(size)]))); return 0
    if len(sys.argv) > 2 and sys.argv[1] == "--less":
        os.makedirs(WORK, exist_ok=True); print("\n# ---\n".join(shorter(*map(int, sys.argv[2].split(":"))))); return 0
    seed, many = int(os.environ.get("SEED", 1)), int(os.environ.get("PROGRAMS", 20))
    shutil.rmtree(WORK, ignore_errors=True); os.makedirs(WORK)
    found = []
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        for said_by in pool.map(lambda k: one(seed, k, size), range(many)):
            for f in said_by: print("  " + f, flush=True)
            found += said_by
    print("  twin: %d programs of %d parts (seed=%d), %s" % (many, size, seed, "%d findings, kept in dist/.twin" % len(found) if found else "nothing found"))
    return 1 if found else 0

sys.exit(main())
