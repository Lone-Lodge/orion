# The models of the template 3d, made in Blender: python models.py <folder>. Colours lie on the corners, so no file has a picture.
import bpy, bmesh, math, random, sys
from mathutils import Vector, noise, Matrix
OUT=sys.argv[1]
def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def lin(c): return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)
def mixc(a,b,t): t=max(0,min(1,t)); return tuple(x+(y-x)*t for x,y in zip(a,b))
def material(name,rough=.9,metal=0,glow=0,colour=(1,1,1)):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Base Color'].default_value=(*lin(colour),1)
    if glow: b.inputs['Emission Color'].default_value=(*lin(colour),1); b.inputs['Emission Strength'].default_value=glow
    m.use_backface_culling=False
    return m
def paint(o,f):
    me=o.data; a=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for p in me.polygons:
        for li in p.loop_indices:
            l=me.loops[li]; a.data[li].color=(*lin(f(me.vertices[l.vertex_index].co, me.corner_normals[li].vector, p)),1)
    me.color_attributes.active_color=a; me.color_attributes.render_color_index=0
def obj(name,me,mat):
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); me.materials.clear(); me.materials.append(mat); return o
def only(o):
    for x in bpy.context.view_layer.objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active=o
def apply(o):
    only(o); bpy.ops.object.convert(target='MESH')
def join(os,name):
    only(os[0])
    for o in os: o.select_set(True)
    bpy.context.view_layer.objects.active=os[0]; bpy.ops.object.join(); os[0].name=name; return os[0]
def save(name):
    n=sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/{name}.glb',export_format='GLB',export_yup=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_texcoords=False,export_animations=False)
    import os; print(name,n,'triangles',os.path.getsize(f'{OUT}/{name}.glb'),'bytes')

BARK=(.36,.29,.25); BARK2=(.22,.175,.155)
LEAF_LOW=(.17,.18,.085); LEAF_MID=(.40,.42,.17); LEAF_TOP=(.60,.60,.26)

def limb(points,radii,sides=9):
    # a bent tube through the points, with ridges as an old trunk has
    bm=bmesh.new(); rings=[]
    P=[Vector(p) for p in points]
    for i,(p,r) in enumerate(zip(P,radii)):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x=d.orthogonal().normalized() if i==0 else (x-d*x.dot(d)).normalized(); y=d.cross(x)
        rings.append([bm.verts.new(p+(x*math.cos(a)+y*math.sin(a))*r*(1+.13*math.sin(3*a+i*.35)+.05*math.sin(5*a-i*.5))) for a in [k/sides*math.tau for k in range(sides)]])
    for a,b in zip(rings,rings[1:]):
        for k in range(sides): bm.faces.new((a[k],a[(k+1)%sides],b[(k+1)%sides],b[k]))
    bm.faces.new(list(reversed(rings[0]))); bm.faces.new(rings[-1])
    me=bpy.data.meshes.new('limb'); bm.to_mesh(me); me.shade_smooth(); return me
def curve(pts,n):
    # Catmull-Rom
    P=[Vector(p) for p in pts]; P=[P[0]*2-P[1]]+P+[P[-1]*2-P[-2]]; out=[]
    for i in range(1,len(P)-2):
        for k in range(n):
            t=k/n; a,b,c,d=P[i-1:i+3]
            out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return out+[P[-2]]
def clumps(spec,seed,res,tris,flat):
    # balls that flow together, with small bumps
    mb=bpy.data.metaballs.new('mb'); mb.resolution=res; mb.threshold=.25
    for (x,y,z,r,f) in spec:
        e=mb.elements.new(type='ELLIPSOID'); e.co=(x,y,z); e.radius=r*1.35; e.size_x=1; e.size_y=1; e.size_z=f; e.stiffness=1.6
    o=bpy.data.objects.new('mb',mb); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); apply(o); o=bpy.context.view_layer.objects.active
    me=o.data
    for v in me.vertices:
        n=noise.fractal(v.co*1.3+Vector((seed,0,0)),1,2,3); v.co+=v.normal*(n*.16)
        if v.normal.z<-.3 and flat: v.co.z+=-v.normal.z*.12
    d=o.modifiers.new('d','DECIMATE'); d.ratio=min(1,tris/max(1,sum(len(p.vertices)-2 for p in me.polygons))); apply(o)
    o.data.shade_smooth(); return o
def leaves(o,many,size,rng,mat,colour):
    # small leaves out of the surface, that are lit as the crown they sit on
    me=o.data; me.calc_loop_triangles(); T=me.loop_triangles; w=[t.area*(1.0 if t.normal.z>-.2 else .55) for t in T]
    V=[];F=[];N=[];C=[]
    for t in rng.choices(T,weights=w,k=many):
        a,b,c=[me.vertices[i] for i in t.vertices]; r,s=rng.random(),rng.random()
        if r+s>1:r,s=1-r,1-s
        p=a.co+(b.co-a.co)*r+(c.co-a.co)*s; n=(a.normal*(1-r-s)+b.normal*r+c.normal*s).normalized()
        side=n.orthogonal().normalized(); side=Matrix.Rotation(rng.random()*math.tau,3,n)@side; up=(n*.75+n.cross(side)*.9).normalized()
        z=size*rng.uniform(.65,1.35); i=len(V)
        V+=[p-n*.03-side*z*.42,p-n*.03+side*z*.42,p+up*z]; F.append((i,i+1,i+2)); N+=[n]*3; C+=[colour(p,n,rng)]*3
    m2=bpy.data.meshes.new('leaves'); m2.from_pydata(V,[],F); m2.normals_split_custom_set_from_vertices(N)
    q=obj('leaves',m2,mat); at=m2.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for l in m2.loops: at.data[l.index].color=(*lin(C[l.vertex_index]),1)
    return q
def crown_colour(low,high):
    def f(p,n,q=None):
        t=.5+.5*n.z; h=(p.z-low)/(high-low); k=.62*t+.3*h+.18*noise.noise(p*1.1)
        return mixc(LEAF_LOW,LEAF_MID,k*2) if k<.5 else mixc(LEAF_MID,LEAF_TOP,k*2-1)
    return f

def tree():
    fresh(); rng=random.Random(4); bark=material('bark',.95); leaf=material('leaf',.95)
    trunk=[(0,0,-.3),(.05,0,.4),(.25,.05,1.4),(.05,.0,2.4)]
    parts=[limb(curve(trunk,5),[.62-.028*i if i>3 else .85-.09*i for i in range(16)],12)]
    tips=[((.05,0,2.2),(-.9,.2,3.1),(-2.1,.4,3.9),(-3.0,.5,4.6)),((.05,0,2.3),(.6,-.3,3.3),(1.5,-.7,4.1),(2.5,-.8,4.8)),((.05,0,2.3),(.0,.8,3.4),(.4,1.8,4.3),(.6,2.5,4.9)),((.0,0,2.3),(-.2,-.7,3.5),(-.6,-1.7,4.4),(-.8,-2.4,4.9)),((.1,0,2.2),(.9,.4,3.0),(2.3,.9,3.7),(3.5,1.1,4.3)),
          ((-1.2,.25,3.3),(-1.5,-.4,4.0),(-1.9,-1.0,4.7)),((1.1,-.5,3.8),(1.0,.3,4.5),(.9,.8,5.2))]
    for t in tips:
        c=curve(t,4); parts.append(limb(c,[(.27 if len(t)==4 else .16)*(1-.72*i/(len(c)-1)) for i in range(len(c))],7))
    os=[obj('limb',m,bark) for m in parts]; t=join(os,'trunk')
    paint(t,lambda p,n,q:mixc(BARK2,BARK,.5+.4*n.z+.5*noise.noise(Vector((p.x*3,p.y*3,p.z*.7)))+.1*math.sin(p.z)))
    spec=[(-2.9,.5,4.9,1.45,.42),(-1.7,-1.0,5.3,1.5,.42),(-1.2,1.4,5.25,1.4,.42),(.3,2.4,5.3,1.5,.42),(-.7,-2.3,5.2,1.45,.42),(.2,.1,5.95,1.9,.42),(2.4,-.8,5.25,1.6,.42),(1.4,-2.0,5.0,1.2,.42),(3.5,1.0,4.75,1.5,.4),(2.0,1.6,5.4,1.5,.42),(-3.9,-.4,4.6,1.0,.4),(4.5,.2,4.5,.95,.4)]
    c=clumps(spec,2,.22,1500,True); c.data.materials.clear(); c.data.materials.append(leaf)
    f=crown_colour(4.2,6.6); paint(c,f)
    q=leaves(c,2600,.2,rng,leaf,lambda p,n,r:mixc(f(p,n),LEAF_TOP if r.random()<.5 else LEAF_MID,r.random()*.45))
    join([c,q],'crown'); save('tree')
def bush():
    fresh(); rng=random.Random(8); leaf=material('leaf',.95)
    c=clumps([(0,0,.5,.8,.8),(.75,.2,.38,.62,.8),(-.7,-.1,.4,.65,.8),(.1,-.5,.32,.55,.8),(-.2,.55,.42,.6,.8)],7,.13,420,False); c.data.materials.clear(); c.data.materials.append(leaf)
    f=crown_colour(-.1,1.15); paint(c,f); q=leaves(c,900,.13,rng,leaf,lambda p,n,r:mixc(f(p,n),LEAF_TOP,r.random()*.4)); join([c,q],'bush'); save('bush')
def rock():
    fresh(); rng=random.Random(12); m=material('rock',.88)
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1)
    # cut flat by planes, as stone that has split
    planes=[]
    for i in range(24):
        z=rng.uniform(-.25,.95); a=i*2.39996+rng.uniform(-.3,.3); r=math.sqrt(1-min(1,z*z)); planes.append((Vector((r*math.cos(a),r*math.sin(a),z)).normalized(),rng.uniform(.66,.86)))
    for v in bm.verts:
        for n,d in planes:
            k=v.co.dot(n)-d
            if k>0: v.co-=n*k
    for v in bm.verts:
        v.co+=v.normal*noise.fractal(v.co*2.2,1,2,3)*.035; v.co.x*=1.45; v.co.y*=1.05; v.co.z=v.co.z*.95+.32
    me=bpy.data.meshes.new('rock'); bm.to_mesh(me); o=obj('rock',me,m)
    d=o.modifiers.new('d','DECIMATE'); d.ratio=.5; apply(o)
    only(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(24)); apply(o)
    TOP=(.50,.46,.45); SIDE=(.27,.255,.26); LOW=(.17,.155,.155)
    paint(o,lambda p,n,q:mixc(mixc(LOW,SIDE,(p.z+.1)*2.2),TOP,(n.z-.15)*1.1+.35*noise.noise(p*2.5))); save('rock')
def blade(V,F,C,base,a,long,wide,rise,colours,n=5,twist=0):
    out=Vector((math.cos(a),math.sin(a),0)); side=Vector((-out.y,out.x,0)); i0=len(V)
    for k in range(n+1):
        t=k/n; p=base+out*long*(t*.35+t*t*.65)+Vector((0,0,rise*math.sin(t*2.0)/math.sin(1.57)))
        w=wide*math.sin(min(1,.18+t*.95)*math.pi)**.8 if t<1 else 0
        c=mixc(colours[0],colours[1],t)
        V+= [p-side*w+Vector((0,0,w*.45)),p,p+side*w+Vector((0,0,w*.45))]; C+=[c,tuple(x*.82 for x in c),c]
    for k in range(n):
        a0=i0+k*3; F+=[(a0,a0+1,a0+4,a0+3),(a0+1,a0+2,a0+5,a0+4)]
def from_lists(name,V,F,C,mat,round_up=None):
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.shade_smooth(); o=obj(name,me,mat)
    if round_up is not None: me.normals_split_custom_set_from_vertices([ (Vector(v)*.6+Vector((0,0,1))*round_up).normalized() for v in V])
    at=me.color_attributes.new('Col','FLOAT_COLOR','CORNER')
    for l in me.loops: at.data[l.index].color=(*lin(C[l.vertex_index]),1)
    return o
def plant():
    fresh(); rng=random.Random(3); m=material('leaf',.7); V=[];F=[];C=[]
    for i in range(15):
        r=i/15; blade(V,F,C,Vector((0,0,-.03)),i*2.39996,.18+.42*r,.055+.02*rng.random(),.72-.3*r+.1*rng.random(),((.17,.20,.07),(.42,.47,.16)))
    from_lists('plant',V,F,C,m,.8); save('plant')
def flower():
    fresh(); rng=random.Random(5); m=material('flower',.85); V=[];F=[];C=[]
    for i in range(11): blade(V,F,C,Vector((0,0,-.03)),i*2.39996,.2+.1*rng.random(),.02,.26+.1*rng.random(),((.20,.24,.08),(.45,.50,.17)),4)
    for i,(x,y,h) in enumerate([(-.12,.03,.62),(.03,-.05,.78),(.15,.06,.56),(-.02,.14,.68)]):
        for a in (0,math.pi/2):
            j=len(V); s=Vector((math.cos(a),math.sin(a),0))*.008
            for z,q in ((0,.25),(h*.6,.7),(h,1)): p=Vector((x*q,y*q,z)); V+=[p-s,p+s]; C+=[(.33,.38,.14)]*2
            F+=[(j,j+1,j+3,j+2),(j+2,j+3,j+5,j+4)]
        top=Vector((x,y,h+.04)); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=.075); bm.verts.ensure_lookup_table(); j=len(V)
        for v in bm.verts:
            k=1+.2*noise.noise(v.co*28+Vector((i*3,0,0))); V.append(top+Vector((v.co.x*k,v.co.y*k,v.co.z*k*.85))); C.append(mixc((.68,.64,.52),(.98,.96,.90),(v.co.z/.075)*.6+.55))
        F+=[tuple(j+v.index for v in f.verts) for f in bm.faces]; bm.free()
    from_lists('flower',V,F,C,m); save('flower')
GOLD=(1,.55,.0)
def star():
    # four points, thick in the middle
    fresh(); m=material('gold',.4,0,1.35,GOLD); V=[(0,.15,0),(0,-.15,0)];n=48;R=[]
    for k in range(n):
        a=k/n*math.tau; c,s=abs(math.cos(a)),abs(math.sin(a)); r=.42/((c**.62+s**.62)**(1/.62))*1.0
        R.append((r*math.cos(a),r*math.sin(a)))
    F=[]
    rings=[(.45,.1),(.85,.04),(1,.0),(.85,-.04),(.45,-.1)]
    for q,y in rings: V+=[(x*q,y,z) for x,z in R]
    for k in range(n):
        l=(k+1)%n; F.append((0,2+l,2+k))
        for j in range(4): F.append((2+j*n+k,2+j*n+l,2+(j+1)*n+l,2+(j+1)*n+k))
        F.append((1,2+4*n+k,2+4*n+l))
    me=bpy.data.meshes.new('star'); me.from_pydata(V,[],F); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); me.shade_smooth(); obj('star',me,m); save('star')
def ring():
    fresh(); m=material('gold',.35,0,1.25,GOLD); bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=12,major_radius=.62,minor_radius=.075,rotation=(math.pi/2,0,0)); o=bpy.context.view_layer.objects.active; only(o); bpy.ops.object.transform_apply(rotation=True); o.data.shade_smooth(); o.data.materials.append(m); save('ring')
def cloud():
    # flat below and round above, and a little light of its own, so that it is pale from below too
    fresh(); m=material('cloud',1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value=(.55,.48,.50,1); m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=1
    c=clumps([(0,0,.35,1.15,.62),(1.3,.1,.2,.85,.55),(-1.35,0,.15,.8,.5),(2.4,0,.02,.6,.4),(-2.5,.1,0,.6,.4),(.55,.3,.7,.7,.7)],1,.16,520,False)
    for v in c.data.vertices:
        if v.co.z<0: v.co.z*=.12
    c.data.shade_smooth(); c.data.materials.clear(); c.data.materials.append(m); paint(c,lambda p,n,q:mixc((.80,.72,.74),(1,.96,.95),.5+.6*n.z)); save('cloud')
for f in (cloud,tree,bush,rock,plant,flower,star,ring): f()
