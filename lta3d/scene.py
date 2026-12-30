import bpy, bmesh, math, random, sys, json, os, glob
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene
def V(*a): return Vector(a)
def P(x,y,z=0): return Vector((x,-z,y))      # mechanism coords: x right, y up, z toward viewer
clamp=lambda u:min(1,max(0,u))
def ss(a,b,t):
    u=clamp((t-a)/(b-a)); return u*u*(3-2*u)
mix=lambda a,b,u:a+(b-a)*u
def keys(t,k):
    if t<=k[0][0]: return k[0][1]
    for i in range(1,len(k)):
        if t<=k[i][0]: return mix(k[i-1][1],k[i][1],ss(k[i-1][0],k[i][0],t))
    return k[-1][1]
# ---------- materials ----------
def mat(name,color,metal=0,rough=.5,coat=0,**kw):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1); b.inputs['Metallic'].default_value=metal; b.inputs['Roughness'].default_value=rough
    b.inputs['Coat Weight'].default_value=coat
    for k,v in kw.items(): b.inputs[k].default_value=v
    return m
def nodes(m):
    nt=m.node_tree; return nt,nt.nodes,nt.links,nt.nodes['Principled BSDF']
def noisy(m,scale,amt_rough=.15,bump=.0,stretch=(1,1,1),vary=0.0):
    nt,N,L,b=nodes(m); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=scale; no.inputs['Detail'].default_value=8
    L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],no.inputs['Vector'])
    base=b.inputs['Roughness'].default_value
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=max(0,base-amt_rough); mr.inputs['To Max'].default_value=min(1,base+amt_rough)
    L.new(no.outputs['Fac'],mr.inputs['Value']); L.new(mr.outputs['Result'],b.inputs['Roughness'])
    if bump:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; L.new(no.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def ramp_mat(m,fac_socket,cols):
    nt,N,L,b=nodes(m); r=N.new('ShaderNodeValToRGB'); el=r.color_ramp.elements
    el[0].position,el[0].color=cols[0][0],(*cols[0][1],1); el[1].position,el[1].color=cols[-1][0],(*cols[-1][1],1)
    for p,c in cols[1:-1]: e=el.new(p); e.color=(*c,1)
    L.new(fac_socket,r.inputs['Fac']); L.new(r.outputs['Color'],b.inputs['Base Color'])
def wood(name,dark,light,rough=.38,scale=1.0):
    m=mat(name,light,0,rough,coat=.25); nt,N,L,b=nodes(m)
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.12*scale,2.2*scale,2.2*scale)
    no=N.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=3; no.inputs['Detail'].default_value=12; no.inputs['Distortion'].default_value=1.6
    L.new(tc.outputs['Object'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],no.inputs['Vector'])
    ramp_mat(m,no.outputs['Fac'],[(.36,dark),(.5,light),(.58,dark),(.66,light)])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.03; L.new(no.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
lacquer=mat('lacquer',(.006,.006,.007),0,.16,coat=1.0); noisy(lacquer,6,.05,bump=.02)
gold=noisy(mat('gold',(.80,.56,.18),1,.24),9,.08)
steel=noisy(mat('steel',(.58,.59,.60),1,.24),4,.10,bump=.015,stretch=(1,1,14))
chrome=noisy(mat('chrome',(.72,.73,.74),1,.09),7,.05)
dsteel=noisy(mat('dsteel',(.20,.21,.22),1,.38),8,.12,bump=.08)
castcut=noisy(mat('castcut',(.33,.33,.34),1,.45),40,.12,bump=.12)
brass=noisy(mat('brass',(.78,.52,.20),1,.27),8,.1,bump=.02)
table_w=wood('tablewood',(.055,.020,.008),(.23,.095,.032),.3,.55)
shelf_w=wood('shelfwood',(.04,.018,.008),(.14,.065,.028),.55)
def thread_mat(name,c):
    m=mat(name,c,0,.55); nt,N,L,b=nodes(m); b.inputs['Sheen Weight'].default_value=.4; noisy(m,60,.1,bump=.25); return m
red=thread_mat('red',(.62,.018,.006)); teal=thread_mat('teal',(.005,.16,.20))
def cloth_mat(name,c):
    m=mat(name,c,0,.92); nt,N,L,b=nodes(m); b.inputs['Sheen Weight'].default_value=.5
    tc=N.new('ShaderNodeTexCoord'); w=[]
    for ax in ('X','Y'):
        wv=N.new('ShaderNodeTexWave'); wv.bands_direction=ax; wv.inputs['Scale'].default_value=7.5; wv.inputs['Distortion'].default_value=.6; L.new(tc.outputs['Object'],wv.inputs['Vector']); w.append(wv)
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(w[0].outputs['Fac'],mu.inputs[0]); L.new(w[1].outputs['Fac'],mu.inputs[1])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.05; L.new(mu.outputs[0],bp.inputs['Height']); L.new(bp.outputs['Normal'],b.inputs['Normal'])
    ramp_mat(m,mu.outputs[0],[(0,tuple(x*.55 for x in c)),(1,c)])
    return m
linen=cloth_mat('linen',(.62,.46,.26)); denim=cloth_mat('denim',(.07,.14,.22))
brick=mat('brick',(.3,.1,.05),0,.85); nt,N,L,b=nodes(brick)
tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(math.radians(90),0,0); L.new(tc.outputs['Object'],mp.inputs['Vector'])
bt=N.new('ShaderNodeTexBrick'); bt.inputs['Scale'].default_value=.55; bt.inputs['Color1'].default_value=(.20,.065,.03,1); bt.inputs['Color2'].default_value=(.11,.04,.022,1); bt.inputs['Mortar'].default_value=(.22,.17,.12,1); bt.inputs['Mortar Size'].default_value=.02
L.new(mp.outputs['Vector'],bt.inputs['Vector']); L.new(bt.outputs['Color'],b.inputs['Base Color'])
bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; L.new(bt.outputs['Fac'],bp.inputs['Height']); bp.invert=True; L.new(bp.outputs['Normal'],b.inputs['Normal'])
glow=mat('glow',(1,.9,.72),0,1); b=glow.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.82,.55,1); b.inputs['Emission Strength'].default_value=4.0
glass=mat('glass',(.55,.75,.65),0,.06,**{'Transmission Weight':1.0,'IOR':1.45})
# ---------- geometry helpers ----------
def obj(name,me,m=None,parent=None):
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o)
    if m: o.data.materials.append(m)
    if parent: o.parent=parent
    return o
def empty(name,parent=None,loc=(0,0,0),scale=1):
    o=bpy.data.objects.new(name,None); S.collection.objects.link(o); o.location=loc; o.scale=(scale,)*3
    if parent:o.parent=parent
    return o
def smooth(o,angle=40):
    me=o.data
    for p in me.polygons:p.use_smooth=True
    me.set_sharp_from_angle(angle=math.radians(angle))
def bevel(o,w,seg=3):
    md=o.modifiers.new('bev','BEVEL'); md.width=w; md.segments=seg; md.limit_method='ANGLE'; md.angle_limit=math.radians(35); md.harden_normals=False
def finish(bm,name,m,parent,bev=0,seg=3,sm=True):
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=obj(name,me,m,parent)
    if sm: smooth(o)
    if bev: bevel(o,bev,seg)
    return o
def box(sx,sy,sz,m,loc,parent=None,bev=0,seg=3,rot=None):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(sx,sy,sz),verts=bm.verts)
    o=finish(bm,'box',m,parent,bev,seg); o.location=loc
    if rot:o.rotation_euler=rot
    return o
def cyl(r,h,m,loc,parent=None,axis='Z',seg=64,bev=0,r2=None):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h)
    if axis=='Y': bmesh.ops.rotate(bm,matrix=Matrix.Rotation(math.pi/2,3,'X'),verts=bm.verts)
    if axis=='X': bmesh.ops.rotate(bm,matrix=Matrix.Rotation(math.pi/2,3,'Y'),verts=bm.verts)
    o=finish(bm,'cyl',m,parent,bev,3); o.location=loc; return o
def prism(pts,y0,y1,m,parent=None,bev=0,seg=4,holes=()):
    """pts: list of (x,z) in the vertical plane, extruded along Y from y0 (front) to y1."""
    bm=bmesh.new(); edges=[]
    def loop(ps):
        vs=[bm.verts.new((x,y0,z)) for x,z in ps]
        for i in range(len(vs)): edges.append(bm.edges.new((vs[i],vs[(i+1)%len(vs)])))
    loop(pts)
    for h in holes: loop(h)
    r=bmesh.ops.triangle_fill(bm,use_beauty=True,edges=edges)
    faces=[f for f in r['geom'] if isinstance(f,bmesh.types.BMFace)]
    ex=bmesh.ops.extrude_face_region(bm,geom=faces)
    bmesh.ops.translate(bm,vec=(0,y1-y0,0),verts=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)])
    return finish(bm,'prism',m,parent,bev,seg)
def lathe(profile,m,loc,parent=None,seg=64):
    bm=bmesh.new(); rings=[[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] for r,z in profile]
    for a,b_ in zip(rings,rings[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b_[(i+1)%seg],b_[i]))
    o=finish(bm,'lathe',m,parent); o.location=loc; return o
def bez(p0,p1,p2,p3,n=20):
    return [tuple((1-t)**3*p0[i]+3*(1-t)**2*t*p1[i]+3*(1-t)*t*t*p2[i]+t**3*p3[i] for i in range(len(p0))) for t in (k/n for k in range(1,n+1))]
def path(start,*segs):
    out=[start]
    for c1,c2,e in segs: out+=bez(out[-1],c1,c2,e)
    return out
def crom(pts,step=.05):
    pts=[Vector(p) for p in pts]; out=[]
    ext=[pts[0]*2-pts[1]]+pts+[pts[-1]*2-pts[-2]]
    for i in range(1,len(ext)-2):
        a,b_,c,d=ext[i-1:i+3]; n=max(3,int((c-b_).length/step)+1)
        for k in range(n):
            t=k/n; t2=t*t; t3=t2*t
            # tension .25 keeps corners crisp where the thread turns in the cloth
            m1=(c-a)*.32; m2=(d-b_)*.32
            out.append(b_*(2*t3-3*t2+1)+m1*(t3-2*t2+t)+c*(-2*t3+3*t2)+m2*(t3-t2))
    out.append(pts[-1]); return out
class Thread:
    """two-ply twisted thread along a path"""
    def __init__(self,m,r,parent,twist=14.0,plies=2,res=3):
        self.r,self.tw,self.n=r,twist,plies
        cu=bpy.data.curves.new('th','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r*.62 if plies>1 else r; cu.bevel_resolution=res; cu.use_fill_caps=True
        cu.materials.append(m); self.o=bpy.data.objects.new('th',cu); S.collection.objects.link(self.o); self.o.parent=parent
    def set(self,pts,step=.035):
        cu=self.o.data; cu.splines.clear()
        self.o.hide_render=not pts
        if not pts: return
        q=crom(pts,step); normal=Vector((0,0,1)); s=0; frames=[]
        for i,p in enumerate(q):
            tang=(q[min(i+1,len(q)-1)]-q[max(i-1,0)]).normalized()
            normal=(normal-tang*normal.dot(tang))
            if normal.length<1e-5: normal=tang.orthogonal()
            normal.normalize()
            if i: s+=(p-q[i-1]).length
            frames.append((p,normal.copy(),tang.cross(normal),s))
        for k in range(self.n):
            sp=cu.splines.new('POLY'); sp.points.add(len(frames)-1)
            for i,(p,a,b_,s_) in enumerate(frames):
                ang=s_*self.tw+2*math.pi*k/self.n; off=self.r*(.45 if self.n>1 else 0)
                v=p+a*math.cos(ang)*off+b_*math.sin(ang)*off
                sp.points[i].co=(*v,1)
# ---------- the workshop ----------
W=empty('workshop')
TOP=-1.55        # table surface
for i in range(7):
    box(30,1.28,.6,table_w,(0,-3.3+i*1.3,TOP-.3),W,bev=.035)
for x in (-9,9): box(.8,6,6,table_w,(x,1,TOP-3.6),W,bev=.08)
box(60,.4,34,brick,(0,12,4),W)
# window with mullions
box(7.6,.2,8.6,glow,(-7.5,11.7,5.2),W)
for dx in (-3.9,0,3.9): box(.32,.35,9.0,shelf_w,(-7.5+dx,11.5,5.2),W,bev=.04)
for dz in (-4.4,0,4.4): box(8.2,.35,.32,shelf_w,(-7.5,11.5,5.2+dz),W,bev=.04)
# shelves with spools, jars
for z in (3.2,6.4):
    box(13,1.6,.25,shelf_w,(6.5,11,z),W,bev=.04)
    x=.6
    while x<12.5:
        kind=random.random()
        if kind<.55:
            c=mat('sp',(random.uniform(.03,.5),random.uniform(.02,.25),random.uniform(.02,.3)),0,.5)
            h=random.uniform(.6,.95); cyl(.34,h,c,(x,11,z+.12+h/2),W,seg=32)
            for e in (0,h+.02): cyl(.44,.1,shelf_w,(x,11,z+.14+e),W,seg=32,bev=.02)
        elif kind<.8:
            lathe([(0,0),(.45,0),(.5,.1),(.5,1.0),(.32,1.2),(.32,1.35),(0,1.35)],glass,(x,11,z+.13),W,32)
        else:
            box(.9,.9,random.uniform(.5,.9),mat('bx',(.18,.11,.05),0,.7),(x,11,z+.55),W,bev=.05)
        x+=random.uniform(1.0,1.7)
# oil can, pin cushion, fabric bolts, scissors rings
lathe([(0,0),(.75,0),(.8,.12),(.72,.95),(.45,1.25),(.14,1.45),(.09,2.1),(.04,2.7),(0,2.7)],brass,(7.4,2.6,TOP),W)
pc=cyl(.62,.55,mat('pin',(.35,.015,.01),0,.85,**{'Sheen Weight':.6}),(5.6,-1.9,TOP+.28),W,bev=.25)
for i in range(16):
    a=random.uniform(0,6.28); r=random.uniform(.05,.45); p=V(5.6+r*math.cos(a),-1.9+r*math.sin(a),TOP+.55)
    cyl(.018,.55,chrome,(p.x,p.y,p.z+.22),W,seg=8)
    lathe([(0,-.07),(.06,-.04),(.07,0),(.06,.04),(0,.07)],mat('hd',(random.random(),random.random()*.6,random.random()*.6),0,.3),(p.x,p.y,p.z+.52),W,16)
for i,c in enumerate([(.05,.09,.16),(.25,.04,.03),(.45,.34,.18)]):
    cyl(.62,5.5,cloth_mat('bolt%d'%i,c),(10.0-i*.25,5.5+i*.2,TOP+.62+(1.16 if i==2 else 0)) if i<3 else (0,0,0),W,axis='X',bev=.1) if True else None
# ---------- sewing machine ----------
MX=empty('machine')
NX=-4.1      # needle position
BED=0.0      # bed surface (cloth rests on it)
def arm_outline():
    s=path((2.9,.0),((2.9,.3),(2.9,.6),(2.9,.6)))
    return None
outline=path((2.9,-.05),((3.7,-.05),(4.3,-.05),(4.9,-.05)),((4.7,1.2),(5.05,2.2),(5.0,3.1)),((4.95,4.35),(3.8,4.6),(2.6,4.55)),((.6,4.5),(-1.2,4.15),(-3.0,4.4)),((-4.3,4.6),(-4.7,4.1),(-4.65,3.3)),((-4.62,2.8),(-4.58,2.3),(-4.55,1.85)),((-4.0,1.85),(-3.5,1.85),(-2.95,1.85)),((-2.9,2.6),(-2.6,2.95),(-1.7,2.95)),((0,2.95),(.6,2.75),(1.9,2.8)),((2.9,2.85),(3.2,2.3),(3.15,1.6)),((3.1,1),(3.0,.5),(2.9,-.05)))[:-1]
prism(outline,-.55,.55,lacquer,MX,bev=.34,seg=8)
# face plate on the head, with screws
box(1.35,.12,1.9,chrome,(-3.85,-.62,3.05),MX,bev=.22,seg=6)
for z in (2.45,3.65): cyl(.11,.1,dsteel,(-3.85,-.7,z),MX,axis='Y',bev=.03)
# decals
def gline(pts,r=.022,y=-.585,m=gold):
    t=Thread(m,r,MX,plies=1,res=2); t.set([(x,y,z) for x,z in pts],.15)
gline([(-2.9,4.05),(-1.6,3.92),(-.2,3.9),(1.4,4.1),(2.8,4.18),(3.9,3.9),(4.5,3.1),(4.45,1.7),(4.4,.45)])
gline([(-2.9,3.25),(-1.6,3.32),(-.2,3.22),(1.4,3.22),(2.6,3.18),(3.4,2.8),(3.7,1.9),(3.55,.45)])
for k in range(-1,2,2):
    gline([(-2.6,3.66),(-2.0,3.66+.2*k),(-1.3,3.66),(-.7,3.66-.16*k),(0,3.66),(.7,3.66+.24*k),(1.6,3.66),(2.4,3.66-.14*k),(2.9,3.66)],.018)
for i,x in enumerate((-2.6,-1.3,0,1.6,2.9)):
    lathe([(0,-.02),(.13,0),(0,.09)],gold,(x,-.56,3.66),MX,8).rotation_euler=(math.pi/2,0,0)
    for a in range(6): cyl(.038,.03,gold,(x+.2*math.cos(a*1.047),-.575,3.66+.2*math.sin(a*1.047)),MX,axis='Y',seg=12)
for x in (4.0,4.25): 
    for z in (.9,1.4,1.9): cyl(.05,.03,gold,(x,-.585,z),MX,axis='Y',seg=12)
# handwheel
wheel=empty('wheel',MX,(5.75,0,3.0))
def torus(R,r,m,parent,loc,axis='X',seg=96):
    bm=bmesh.new(); n=24
    rings=[]
    for i in range(seg):
        a=2*math.pi*i/seg; ring=[]
        for j in range(n):
            b_=2*math.pi*j/n; rr=R+r*math.cos(b_)
            p=(r*math.sin(b_),rr*math.cos(a),rr*math.sin(a)) if axis=='X' else (rr*math.cos(a),r*math.sin(b_),rr*math.sin(a))
            ring.append(bm.verts.new(p))
        rings.append(ring)
    for i in range(seg):
        for j in range(n): bm.faces.new((rings[i][j],rings[(i+1)%seg][j],rings[(i+1)%seg][(j+1)%n],rings[i][(j+1)%n]))
    o=finish(bm,'torus',m,parent); o.location=loc; return o
torus(1.2,.2,chrome,wheel,(0,0,0)); torus(1.0,.07,lacquer,wheel,(0,0,0))
for i in range(3): box(.14,.17,2.2,lacquer,(0,0,0),wheel,bev=.06,rot=(i*math.pi/3,0,0))
cyl(.34,.55,chrome,(0,0,0),wheel,axis='X',bev=.08); cyl(.2,1.0,dsteel,(5.2,0,3.0),MX,axis='X',bev=.04)
# spool pin and spool
cyl(.06,1.4,chrome,(.6,0,5.2),MX)
for z in (4.68,5.72): cyl(.52,.14,wood('spw',(.25,.13,.05),(.55,.36,.18),.4,3),(.6,0,z),MX,bev=.05)
cyl(.38,.9,thread_mat('spool_red',(.55,.015,.006)),(.6,0,5.2),MX)
for i in range(26): torus(.385,.017,red,MX,(.6,0,4.79+i*.033),'X',48).rotation_euler=(0,math.pi/2,0)
cyl(.2,.14,brass,(-3.7,-.72,3.9),MX,axis='Y',bev=.05); cyl(.09,.3,chrome,(-3.7,-.8,3.9),MX,axis='Y',bev=.03)
ext_thread=Thread(red,.03,MX,twist=40)
# pillar base and bed: hollow casting with a removable front section around the needle
box(2.9,2.9,1.2,lacquer,(3.9,0,-.66),MX,bev=.3,seg=8)
box(7.9,.35,1.2,lacquer,(-1.45,1.3,-.66),MX,bev=.14,seg=6)     # back wall
box(7.9,.5,.12,lacquer,(-1.45,.98,-.07),MX,bev=.05)
box(5.3,2.3,.14,lacquer,(-.15,-.3,-.08),MX,bev=.06)           # bed top right of the needle
box(5.3,.3,1.2,lacquer,(-.15,-1.3,-.66),MX,bev=.14,seg=6)     # front wall right
front=[box(2.6,.3,1.2,lacquer,(-4.1,-1.3,-.66),MX,bev=.14,seg=6),box(2.6,2.1,.1,chrome,(-4.1,-.35,-.06),MX,bev=.04)]
box(.3,2.9,1.2,lacquer,(-5.55,0,-.66),MX,bev=.14,seg=6)
for x in (-5.2,4.8):
    for y in (-1.1,1.1): cyl(.3,.34,dsteel,(x,y,TOP+.17),MX,bev=.08)
gline([(-2.6,-.66),(2.3,-.66)],.03,-1.47); gline([(-2.6,-.34),(-1,-.3),(0,-.46),(1,-.3),(2.3,-.34)],.018,-1.47)
for x in (-2.4,2.2): cyl(.1,.06,chrome,(x,-1.46,-1.0),MX,axis='Y',bev=.02)
# head internals: needle bar and presser bar
nbar=cyl(.13,1.6,chrome,(NX,.0,1.75),MX,bev=.02)
pbar=cyl(.09,1.6,chrome,(-3.35,.35,1.35),MX,bev=.02)
# cloth on the bed (whole-machine shots only)
def sheet(x0,x1,y0,y1,z,th,m,parent,wrinkle=.0,drape=0.0):
    nx,ny=90,60; bm=bmesh.new(); g=[]
    for j in range(ny+1):
        y=mix(y0,y1,j/ny); row=[]
        for i in range(nx+1):
            x=mix(x0,x1,i/nx)
            h=wrinkle*(math.sin(x*3.1+y*1.3)*math.sin(y*2.3-x*.7)) 
            if y<-1.45: h-=min(1.45,(-1.45-y)*2.2)
            row.append(bm.verts.new((x,y,z+h)))
        g.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((g[j][i],g[j][i+1],g[j+1][i+1],g[j+1][i]))
    o=finish(bm,'sheet',m,parent); md=o.modifiers.new('sol','SOLIDIFY'); md.thickness=th; return o
wcloth=sheet(-6.8,-2.7,-2.6,1.6,BED+.06,.05,denim,MX,.02)
dash=[box(.14,.035,.02,red,(-4.3-i*.22,0,BED+.11),MX,bev=.008) for i in range(12)]
# ---------- mechanism (cutaway), scaled into the bed under the needle ----------
SC=.34
M=empty('mech',None,(NX,0,.0),SC)
cloth_cut=[]
for x0,x1,z0,z1,m in [(-7,4.2,.25,.50,linen),(-7,4.2,0,.24,denim)]:
    o=prism([(x0,z0),(x1,z0),(x1,z1),(x0,z1)],.04,1.9,m,M,bev=.03,seg=2); cloth_cut.append(o)
def holed_plate(x0,x1): return prism([(x0,-.34),(x1,-.34),(x1,-.01),(x0,-.01)],-.05,2.2,chrome,M,bev=.035,seg=2)
holed_plate(-3.9,-.36); holed_plate(.36,3.6)
for s in (-1,1):
    for x in (-3.0,-2.2,2.2,2.9): pass
# feed dogs (teeth) in the plate
dogs=empty('dogs',M)
for cx in (-1.5,1.5):
    pts=[(cx-.75,-.62)]
    for k in range(6): pts+= [(cx-.75+k*.25,-.22),(cx-.75+k*.25+.17,.0),(cx-.75+k*.25+.25,-.22)]
    pts+=[(cx+.75,-.62)]
    prism(pts,.55,1.0,dsteel,dogs,bev=.012,seg=2)
# presser foot
for s in (-1,1):
    prism([(s*.42,.53),(s*1.35,.53),(s*1.62,.82),(s*1.5,.86),(s*1.3,.70),(s*.42,.70)],.0,.8,chrome,M,bev=.04)
box(.3,.3,3.4,chrome,(.95,.55,2.4),M,bev=.08)
# needle: round shank tapering to a ground point, long groove, eye near the point
needle=empty('needle',M); needle.scale=(1.35,1.2,1)
def needle_mesh(eye_z,ln,parent,w=.24):
    hw=w/2
    outline_=[(0,0),(hw*.55,.16),(hw*.9,.34),(hw,.55),(hw,ln),(-hw,ln),(-hw,.55),(-hw*.9,.34),(-hw*.55,.16)]
    hole=[(w*.2*math.cos(a),eye_z+.17*math.sin(a)) for a in (2*math.pi*i/24 for i in range(24))]
    o=prism(outline_,-.08,.08,steel,parent,bev=.055,seg=4,holes=[hole])
    g=Thread(dsteel,.022,parent,plies=1,res=2); g.set([(0,-.085,eye_z+.2),(0,-.085,ln-.1)],.5)
    return o
needle_mesh(.42,3.4,needle)
lathe([(0,3.3),(.13,3.3),(.24,3.55),(.24,4.3),(.34,4.34),(.34,5.9),(.2,6.0),(0,6.0)],chrome,(0,0,0),needle)
cyl(.11,.5,brass,(.42,0,4.0),needle,axis='X',bev=.04)
# bobbin, bobbin case and rotary hook
BOB=empty('bob',M,(0,0,-2.75))
def ring_pts(r,n=64,a0=0,a1=2*math.pi): return [(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n)) for i in range(n+(0 if abs(a1-a0-2*math.pi)<1e-6 else 1))]
def disc_holes(r,y0,y1,m,parent):
    hs=[[(.47*math.cos(k*math.pi/2+.4)+.17*math.cos(a),.47*math.sin(k*math.pi/2+.4)+.17*math.sin(a)) for a in (2*math.pi*i/20 for i in range(20))] for k in range(4)]
    hs.append(ring_pts(.13,20))
    return prism(ring_pts(r),y0,y1,m,parent,bev=.018,seg=2,holes=hs)
disc_holes(.80,-.36,-.27,steel,BOB); disc_holes(.80,.27,.36,steel,BOB)
cyl(.3,.55,steel,(0,0,0),BOB,axis='Y')
for i in range(13):
    r=.34+i*.026
    for y in (-.19,0,.19):
        torus(r if i<12 else .66,.032,teal,BOB,(0,y+random.uniform(-.02,.02),0),'Y',64) if i>=8 else None
cyl(.56,.52,teal,(0,0,0),BOB,axis='Y')
cyl(.12,.95,chrome,(0,-.05,0),BOB,axis='Y',bev=.05)
# the hook basket behind, and its shaft
prism(ring_pts(1.62),.62,.95,dsteel,BOB,bev=.08,holes=[ring_pts(1.05)])
prism(ring_pts(1.1),.85,.98,steel,BOB,bev=.03)
for k in range(5):
    a=k*2*math.pi/5+.3; cyl(.11,.1,brass,(1.35*math.cos(a),.6,1.35*math.sin(a)),BOB,axis='Y',bev=.03)
cyl(.4,1.4,chrome,(0,1.6,0),BOB,axis='Y',bev=.08)
hook=empty('hook',BOB)
def arc(r0f,r1f,a0,a1,n=70):
    outer=[];inner=[]
    for i in range(n+1):
        u=i/n; a=math.radians(mix(a0,a1,u)); outer.append((r1f(u)*math.cos(a),r1f(u)*math.sin(a))); inner.append((r0f(u)*math.cos(a),r0f(u)*math.sin(a)))
    return outer+inner[::-1]
beak_out=lambda u: keys(u,[[0,1.56],[.07,1.54],[.22,1.45],[.8,1.45],[1,1.38]])
beak_in=lambda u: keys(u,[[0,1.53],[.1,1.33],[.22,1.20],[.8,1.20],[1,1.30]])
prism(arc(beak_in,beak_out,-9,222),-.10,.10,chrome,hook,bev=.04,seg=3)
prism(arc(lambda u:1.1,lambda u:1.24,60,215),.1,.6,steel,hook,bev=.03)
for a in (70,140,205): cyl(.065,.06,dsteel,(1.33*math.cos(math.radians(a)),-.11,1.33*math.sin(math.radians(a))),hook,axis='Y',bev=.015)
# lower shaft and supports inside the bed
cyl(.2,9,chrome,(5.4,1.5,-2.75),M,axis='X',bev=.04)
for x in (2.6,7.5): box(.6,1.0,1.6,dsteel,(x,1.5,-2.75),M,bev=.15)
# take-up lever
lever=empty('lever',M,(-3.1,.45,3.3))
prism([(-.1,-.2),(1.75,-.11),(1.95,0),(1.75,.11),(-.1,.2)],-.06,.06,chrome,lever,bev=.04)
cyl(.25,.3,dsteel,(0,0,0),lever,axis='Y',bev=.05); torus(.17,.06,chrome,lever,(1.78,-.08,0),'Y',48)
top_t=Thread(red,.066,M,twist=22); bot_t=Thread(teal,.066,M,twist=22)
seamR=[Thread(red,.062,M,twist=23) for _ in range(9)]; seamT=[Thread(teal,.062,M,twist=23) for _ in range(9)]
demo=Thread(red,.072,M,twist=20)
PITCH=1.15
needleY=lambda p: keys(p,[[0,1.55],[.30,-1.95],[.42,-1.7],[.66,1.25],[1,1.55]])
hookAng=lambda p: math.pi/2-(p-.42)*math.pi*4
def hookPt(p):
    a=hookAng(p); return P(math.cos(a)*1.38,-2.75+math.sin(a)*1.38,0)
def mech(p,count=5,loop=True,bottom=True):
    yn=needleY(p); needle.location=(0,0,yn); eyeP=P(.01,yn+.42,.14)
    hook.rotation_euler=(0,-hookAng(p),0)
    lv=keys(p,[[0,.1],[.35,-.42],[.74,-.5],[.92,.42],[1,.1]]); lever.rotation_euler=(0,-lv,0)
    lp=P(-3.1+1.75*math.cos(lv),3.3+1.75*math.sin(lv),-.45)
    fu=clamp((p-.9)/.1)
    xs=[-PITCH*k-(PITCH*fu if p>.9 else 0) for k in range(1,count+1)]
    if p>.9 and loop: xs.append(-PITCH*fu)
    xs.sort(reverse=True)
    dogs.location=(-.3*math.sin(clamp((p-.88)/.12)*math.pi),0,keys(p,[[0,-.1],[.86,-.1],[.9,.08],[.98,.08],[1,-.1]]))
    for i in range(9):
        if i<len(xs):
            x=xs[i]; e=[P(x,.22,.06),P(x,.47,.12),P(x-.14,.58,.14)]
            if i+1<len(xs):
                x2=xs[i+1]
                seamR[i].set(e+[P((x+x2)/2,.585,.14),P(x2+.14,.58,.14),P(x2,.47,.12),P(x2,.22,.06)])
                seamT[i].set([P(x,.22,.06),P(x,0,.1),P(x-.14,-.06,.12),P((x+x2)/2,-.07,.13),P(x2+.14,-.06,.12),P(x2,0,.1),P(x2,.22,.06)])
            else:
                seamR[i].set(e+[P(x-1.6,.585,.14),P(x-7,.585,.14)]); seamT[i].set([P(x,.22,.06),P(x,0,.1),P(x-.3,-.07,.13),P(x-7,-.07,.13)])
        else: seamR[i].set(None); seamT[i].set(None)
    prev=next((x for x in xs if x<-.01),None); prevPt=[P(prev*.5,.585,.14),P(prev,.47,.12)] if prev is not None else []
    apex=None; d=0
    if loop:
        if .31<p<=.42:
            u=ss(.31,.42,p); apex=P(.64*u,mix(yn+.42,-1.38,u),0); d=.06*u
        elif .42<p<=.74: apex=hookPt(p); d=.52*ss(.42,.5,p)
        elif .74<p<.92:
            u=ss(.74,.92,p); a=hookPt(.74); c=P(.5,-.9,0); e=P(0,.22,0); apex=a*(1-u)**2+c*(2*u*(1-u))+e*(u*u); d=.52*(1-ss(.74,.86,p))
    start=[lp,P(-1.0,3.0,-.25),P(-.16,2.2,.14)]
    if loop and p>=.92: pts=[lp,P(-.7,2.0,0),P(-.06,.75,.12),P(0,.22,.08)]
    elif apex is not None and p>.42:
        sp=ss(.45,.58,p)*(1-ss(.72,.84,p))
        def mid(z):
            return P(mix(apex.x*.5,apex.x*.3+(-1.05 if z>0 else 1.05),sp), mix((apex.z-.3)*.5,-2.45,sp), z*1.3)
        pts=start[:2]+[P(-.14,1.2,.14),P(-.05,.3,.12),P(0,-.38,.12),mid(d),apex,mid(-d),P(.04,-.38,-.08),P(.02,.22,0)]+prevPt
    elif apex is not None: pts=start+[eyeP,apex,P(.15,-.6,.1),P(.11,.22,.12),P(-.1,.58,.18)]+prevPt
    elif yn+.42<.55: pts=start+[eyeP,P(.15,(yn+.42+.3)/2,.12),P(.12,.52,.14),P(-.1,.59,.18)]+prevPt
    else: pts=start+[eyeP,P(.08,max(.66,yn+.2),.14),P(-.17,.59,.18)]+prevPt
    top_t.set(pts)
    last=prev if prev is not None else -6
    bot_t.set([P(-.62,-2.55,.45),P(-1.05,-1.3,.4),P(-.32,-.4,.18),P(last*.5,-.1,.13),P(last,0,.1)] if bottom else None)
def hand_demo(u):
    k=1-ss(.45,1,u); pts=[P(-7,.6,.14)]
    for x in (-3,-.8,1.4,3.6):
        pts+=[P(x-.55,.6,.14),P(x-.14,.52,.14),P(x-.12,-.12,.14),P(x-.32*k,-1.1*k-.09,.14),P(x+.32*k,-1.1*k-.09,.14),P(x+.12,-.12,.14),P(x+.14,.52,.14),P(x+.55,.6,.14)]
    off=ss(.55,1,u)*-2.5; demo.set([q+Vector((off,0,0)) for q in pts])
def tree(o): 
    yield o
    for c in o.children: yield from tree(c)
def show(o,v):
    for c in tree(o):
        c.hide_render=not v
# ---------- lights, camera, render ----------
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree
env=nt.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(glob.glob(os.path.join(os.path.dirname(bpy.__file__).split('/bpy/5.3')[0],'**','studiolights','world','interior.exr'),recursive=True)[0])
bg=nt.nodes['Background']; nt.links.new(env.outputs['Color'],bg.inputs['Color']); bg.inputs['Strength'].default_value=.55
def area(loc,tgt,power,color,size):
    l=bpy.data.lights.new('a','AREA'); l.energy=power; l.color=color; l.size=size
    o=bpy.data.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(*tgt)-V(*loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-9,-6,8),(-2,0,0),1300,(1,.87,.68),3.5)     # warm window key
area((9,-8,4),(0,0,1),350,(.78,.86,1.0),7)        # cool fill
area((3,7,8),(0,0,2),900,(1,.74,.45),2.5)         # rim
area((6,6,9),(5,11,4),500,(1,.8,.55),3)           # shelves
fill=area((-4.1,-4,.2),(-4.1,0,-.6),25,(1,.93,.82),2.0)
cam=bpy.data.cameras.new('c'); cam.lens=60; co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
cam.dof.use_dof=True
def look(loc,tgt,fstop,lens=60):
    co.location=loc; co.rotation_euler=(V(*tgt)-V(*loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens
    cam.dof.focus_distance=(V(*tgt)-V(*loc)).length; cam.dof.aperture_fstop=fstop
S.render.engine='CYCLES'; S.cycles.device='CPU'; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'
S.cycles.max_bounces=6; S.cycles.transparent_max_bounces=6; S.cycles.caustics_reflective=False; S.cycles.caustics_refractive=False
S.render.use_persistent_data=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.15
def setres(pct,samples):
    S.render.resolution_x=1920; S.render.resolution_y=1080; S.render.resolution_percentage=pct; S.cycles.samples=samples
    S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03
def closeup(on):
    show(M,on)
    for o in front: o.hide_render=on
    for o in [wcloth,nbar,pbar]+dash: o.hide_render=on
    show(ext_thread.o,not on)
