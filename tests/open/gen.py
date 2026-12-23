import random,sys,io,contextlib,json
from copy import deepcopy as D
def pick(p,q,n): return D(p) if n%2==0 else D(q)
def early(p,n):
    q=D(p); h=[D(q)]
    for i in range(2):
        q[i]=q[i]+n
        if i==n%3: return D(q)
        h.append(D(q))
    return D(h[0])
def hold(p,n):
    q=[]
    for x in p:
        if x==n: continue
        q=D(q)+[x]
    q=q+[n,n]; s=D(q); q[0]=n+1
    return D(s) if n%2==0 else D(q)
def inner(h,n): return D(h[n%len(h)])
def last(p): return D(p)
def bump(p): q=D(p); q[0]=q[0]+1; return q
slot={}
HELP='''type box: items: list of number, n: number
type tool: work: function(list of number) -> list of number, n: number
define last(p: list of number) -> list of number:
    q = p
define bump(p: list of number) -> list of number:
    edit q = p
    q[0] = q[0] + 1
    q
define arm(p: list of number, q: list of number, n: number) -> list of number:
    choose n % 2:
        0 then p
        else then q
define boxed(p: list of number) -> box:
    box{items: p, n: 1}
define show(tag: text, p: list of number):
    edit s = tag
    loop x in p:
        s = "{s} {x}"
    print_line(s)
define show2(tag: text, h: list of list of number):
    print_line("{tag} {length(h)}")
    loop r in h:
        show(" ", r)
define pick(p: list of number, q: list of number, n: number) -> list of number:
    if n % 2 is 0:
        return p
    q
define early(p: list of number, n: number) -> list of number:
    edit q = p
    edit h = [q]
    loop i in 0 until 2:
        q[i] = q[i] + n
        if i is n % 3:
            return q
        h = append(h, q)
    h[0]
define hold(p: list of number, n: number) -> list of number:
    edit q: list of number = []
    loop x in p:
        if x is n:
            continue
        q = append(q, x)
    q = append(q, n)
    q = append(q, n)
    s = q
    q[0] = n + 1
    if n % 2 is 0 then s else q
define inner(h: list of list of number, n: number) -> list of number:
    h[n % length(h)]
'''
def show(t,p): print(' '.join([t]+[str(x) for x in p]))
def show2(t,h):
    print(t,len(h))
    for r in h: show(' ',r)
def sset(l,i,v): l=D(l); l[i]=v; return l
def mset(l,i,v): l=D(l); l[i]=v; return l
class G:
    def __init__(s,r): s.r=r; s.o=[]; s.p=[]; s.k=0; s.budget=r.randint(8,22)
    def emit(s,d,o,p=None): s.o.append('    '*d+o); s.p.append('    '*d+(p or o))
    def new(s,x): s.k+=1; return x+str(s.k)
    def num(s,sc):
        r=s.r; c=r.randint(0,4)
        if c<2 or not sc['L']: return (str(r.randint(0,9)),)*2
        v=r.choice(sc['L'])
        if c==2: return f'length({v})',f'len({v})'
        if c==3 and sc['N']: return (r.choice(sc['N']),)*2
        i=r.randint(0,1); return (f'({v}[{i}] % 50 + {r.randint(1,9)})',)*2
    def cond(s,sc):
        n=s.num(sc); m=s.r.randint(2,3); k=s.r.randint(0,1)
        return f'{n[0]} % {m} is {k}',f'{n[1]} % {m} == {k}'
    def lst(s,sc,d=0):
        r=s.r; c=r.randint(0,18) if d<2 else 0
        v=r.choice(sc['L'])
        if c<4: return v,f'D({v})'
        n=s.num(sc)
        if c==4: a=s.num(sc); return f'[{n[0]}, {a[0]}]',f'[{n[1]}, {a[1]}]'
        if c==5: e=s.lst(sc,d+1); return f'append({e[0]}, {n[0]})',f'({e[1]}+[{n[1]}])'
        if c==6: e=s.lst(sc,d+1); i=r.randint(0,1); return f'set({e[0]}, {i}, {n[0]})',f'sset({e[1]},{i},{n[1]})'
        if c==7: i=r.randint(0,1); h=r.choice(sc['H']); return f'{h}[{i}]',f'D({h}[{i}])'
        if c==8: k=r.choice('ab'); return f't["{k}"]',f'D(t["{k}"])'
        if c==9: e,f=s.lst(sc,d+1),s.lst(sc,d+1); q=s.cond(sc); return f'(if {q[0]} then {e[0]} else {f[0]})',f'({e[1]} if {q[1]} else {f[1]})'
        if c==10: e,f=s.lst(sc,d+1),s.lst(sc,d+1); return f'pick({e[0]}, {f[0]}, {n[0]})',f'pick({e[1]},{f[1]},{n[1]})'
        if c==11: e=s.lst(sc,d+1); w=r.choice(['early','hold']); return f'{w}({e[0]}, {n[0]})',f'{w}({e[1]},{n[1]})'
        if c==12: h=r.choice(sc['H']); return f'inner({h}, {n[0]})',f'inner({h},{n[1]})'
        e=s.lst(sc,d+1)
        if c==13: return f'box{{items: {e[0]}, n: 1}}.items',e[1]
        if c==14: return f'last({e[0]})',f'last({e[1]})'
        if c==15: return f'box{{..boxed({e[0]}), n: 2}}.items',e[1]
        if c==17: w=r.choice(['last','bump']); return f'tool{{work: {w}, n: 1}}.work({e[0]})',f'{w}({e[1]})'
        if c==18: x=s.new('p'); return f'tool{{work: ({x}: list of number) -> list of number: append({x}, {n[0]}), n: 1}}.work({e[0]})',f'(lambda {x}: {x}+[{n[1]}])({e[1]})'
        f=s.lst(sc,d+1); return f'arm({e[0]}, {f[0]}, {n[0]})',f'pick({e[1]},{f[1]},{n[1]})'
    def sub(s,sc): return {k:list(v) for k,v in sc.items()}
    def block(s,d,sc,loop,inif):
        sc=s.sub(sc); made=[]
        for _ in range(s.r.randint(1,4)): s.stmt(d,sc,loop,inif,made)
        for m in made:
            if s.r.random()<.7: s.emit(d,f'show("{m}", {m})')
        if inif: s.emit(d,'show("-", a)')
    def stmt(s,d,sc,loop,inif,made):
        r=s.r; s.budget-=1
        c=r.randint(0,24)
        if s.budget<0 and c>11: c=c%12
        L=[x for x in sc['L'] if x in 'abc']; v=r.choice(L); h=r.choice(['h','g'])
        if c<=2: n=s.num(sc); i=r.choice(['0','1']+sc['I']); s.emit(d,f'{v}[{i}] = {n[0]}',f'{v}[{i}] = {n[1]}')
        elif c==3: e=s.lst(sc); s.emit(d,f'{v} = {e[0]}',f'{v} = {e[1]}')
        elif c==4:
            n=s.num(sc)
            s.emit(d,f'{v} = append({v}, {n[0]})',f'{v} = {v}+[{n[1]}]')
        elif c==5: e=s.lst(sc); x=s.new('_v'); s.emit(d,f'{x} = {e[0]}',f'{x} = {e[1]}'); sc['L'].append(x); made.append(x)
        elif c in(6,7):
            e=s.lst(sc)
            s.emit(d,f'{h} = append({h}, {e[0]})',f'{h} = {h}+[{e[1]}]')
        elif c==8: e=s.lst(sc); i=r.randint(0,1); s.emit(d,f'{h}[{i}] = {e[0]}',f'{h}[{i}] = {e[1]}')
        elif c==9: e=s.lst(sc); k=r.choice('ab'); s.emit(d,f't["{k}"] = {e[0]}',f't["{k}"] = {e[1]}')
        elif c==10:
            w=r.choice([x for x in L if x!=v]); s.emit(d,f'{v}, {w} = ({w}, {v})',f'{v}, {w} = D({w}), D({v})')
        elif c==11:
            if r.random()<.5: x='g' if h=='h' else 'h'; s.emit(d,f'{h} = {x}',f'{h} = D({x})')
            else: x=s.new('_w'); s.emit(d,f'{x} = {h}',f'{x} = D({h})'); sc['H'].append(x)
        elif c in(12,13):
            q=s.cond(sc); s.emit(d,f'if {q[0]}:',f'if {q[1]}:'); s.block(d+1,sc,loop,True)
            if loop and r.random()<.4: s.emit(d+1,r.choice(['break','continue']))
            if r.random()<.5: s.emit(d,'else:'); s.block(d+1,sc,loop,True)
        elif c in(14,15):
            i=s.new('i'); s.emit(d,f'loop {i} in 0 until 2:',f'for {i} in range(2):'); z=s.sub(sc); z['I'].append(i); z['N'].append(i); s.block(d+1,z,True,inif)
        elif c==16:
            x=s.new('x'); s.emit(d,f'loop {x} in part({v}, 0, 2):' if r.random()<.2 else f'loop {x} in {v}:',f'for {x} in D({v})[:3]:' if 0 else f'for {x} in D({v}):')
            if 'part' in s.o[-1]: s.p[-1]='    '*d+f'for {x} in D({v})[:2]:'
            z=s.sub(sc); z['N'].append(x); s.block(d+1,z,True,inif)
        elif c==17:
            x=s.new('r'); s.emit(d,f'loop {x} in {h}:',f'for {x} in D({h}):'); z=s.sub(sc); z['L'].append(x); s.block(d+1,z,True,inif)
        elif c==18:
            i=s.new('n'); s.emit(d,f'edit {i} = 0',f'{i} = 0'); s.emit(d,'loop:','while True:')
            s.emit(d+1,f'{i} = {i} + 1'); s.emit(d+1,f'if {i} > 3:'); s.emit(d+2,'break'); s.block(d+1,sc,True,inif)
        elif c==19:
            x=s.new('_v'); q=s.num(sc); e=[s.lst(sc) for _ in range(2)]
            tgt=x if r.random()<.5 else v
            s.emit(d,f'{tgt} = choose {q[0]} % 2:',f'if {q[1]} % 2 == 0:')
            s.emit(d+1,'0 then','pass'); s.block(d+2 if 0 else d+2,sc,False,True) if 0 else None
            n=s.num(sc)
            s.o.append('    '*(d+2)+f'{v}[0] = {n[0]}'); s.p.append('    '*(d+1)+f'{v}[0] = {n[1]}')
            s.o.append('    '*(d+2)+e[0][0]); s.p.append('    '*(d+1)+f'{tgt} = {e[0][1]}')
            s.o.append('    '*(d+1)+f'_ then {e[1][0]}'); s.p.append('    '*d+f'else: {tgt} = {e[1][1]}')
            if tgt==x: sc['L'].append(x); made.append(x)
        elif c==21:
            q=s.cond(sc); s.emit(d,f'if {q[0]}:',f'if {q[1]}:')
            for side in range(2):
                e=s.lst(sc); n=s.num(sc)
                s.emit(d+1,f'edit {v} = {e[0]}',f'out_{v} = {v}; {v} = {e[1]}'); s.emit(d+1,f'{v}[1] = {n[0]}',f'{v}[1] = {n[1]}')
                s.emit(d+1,f'show("~", {v})',f'show("~", {v}); {v} = out_{v}')
                if side==0: s.emit(d,'else:')
        elif c==22:
            x=s.new('x'); e,f=s.lst(sc),s.lst(sc); q=s.cond(sc)
            s.emit(d,f'loop {x} in (if {q[0]} then {e[0]} else {f[0]}):',f'for {x} in ({e[1]} if {q[1]} else {f[1]}):')
            z=s.sub(sc); z['N'].append(x); s.block(d+1,z,True,inif)
        elif c==23:
            x=s.new('_v'); q,w=s.num(sc),s.cond(sc); e=[s.lst(sc) for _ in range(3)]
            s.emit(d,f'{x} = choose {q[0]} % 2:',f'{x} = (({e[0][1]} if {w[1]} else {e[1][1]}) if {q[1]} % 2 == 1 else {e[2][1]})')
            s.o+=['    '*(d+1)+'1 then','    '*(d+2)+f'if {w[0]}:','    '*(d+3)+e[0][0],'    '*(d+2)+'else:','    '*(d+3)+e[1][0],'    '*(d+1)+f'else then {e[2][0]}']
            sc['L'].append(x); made.append(x)
        elif c==24:
            e=s.lst(sc); x=s.new('_v'); n=s.num(sc)
            s.emit(d,f'slot_set("s", {e[0]})',f'slot["s"] = {e[1]}')
            s.emit(d,f'edit {x}: list of number = slot_get("s")',f'{x} = D(slot["s"])'); s.emit(d,f'{x}[0] = {n[0]}',f'{x}[0] = {n[1]}')
            s.emit(d,f'edit {x}s: list of number = slot_get("s")',f'{x}s = D(slot["s"])'); s.emit(d,f'show("s", {x}s)')
            made.append(x)
        else:
            f=s.new('f'); m=s.new('m'); n=s.num(sc); i=r.randint(0,1)
            s.emit(d,f'{f} = ({m}: number): {v}[{i}] + {m}',f'{f} = (lambda q: lambda {m}: q[{i}] + {m})(D({v}))')
            n2=s.num(sc); s.emit(d,f'{v}[{i}] = {n2[0]}',f'{v}[{i}] = {n2[1]}')
            s.emit(d,f'print_line("{f} {{{f}(1)}}")',f'print("{f}",{f}(1))')
    def fn(s,name):
        s.emit(0,f'define {name}():',f'def {name}():')
        for v,q in(('a','[1, 2]'),('b','[3, 4]'),('c','a')): s.emit(1,f'edit {v} = {q}',f'{v} = D({q})')
        s.emit(1,'edit h = [a, b]','h = [D(a),D(b)]'); s.emit(1,'edit g = h','g = D(h)')
        s.emit(1,'edit t: table of list of number = {"a": a, "b": c}','t = {"a":D(a),"b":D(c)}')
        sc=dict(L=['a','b','c'],H=['h','g'],I=[],N=[])
        made=[]
        while s.budget>0: s.stmt(1,sc,False,False,made)
        for m in made+['a','b','c']: s.emit(1,f'show("{m}", {m})')
        for m in ['h','g']: s.emit(1,f'show2("{m}", {m})')
        for k in 'ab': s.emit(1,f'show("t{k}", t["{k}"])')
def prog(seed,nf=6):
    r=random.Random(seed); O=[];P=[]
    i=0
    while i<nf:
        g=G(r); g.fn(f'case{i}'); buf=io.StringIO(); env=dict(globals())
        cnt=[0]
        def tr(f,e,a):
            cnt[0]+=1
            if cnt[0]>60000: raise TimeoutError
            return tr
        try:
            exec('\n'.join(g.p),env); sys.settrace(tr)
            with contextlib.redirect_stdout(buf): env[f'case{i}']()
        except TimeoutError: continue
        finally: sys.settrace(None)
        O.append('\n'.join(g.o)); P.append(buf.getvalue()); i+=1
    src=HELP+'\n'.join(O)+'\ndefine main():\n'+''.join(f'    print_line("#{i}")\n    case{i}()\n' for i in range(nf))
    return src,O,P
