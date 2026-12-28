"""Shapes and materials of the hotel's furniture. One tile is one unit, the front looks towards -Y, the floor is z=0."""
import bpy,math,random,os
import numpy as np
from mathutils import Vector,Matrix,Euler
R=random.Random(7);pi=math.pi
def lin(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in(0,2,4)]
    return tuple(v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4 for v in c)+(1,)
M={}
def mat(name,color='#888888',rough=.5,metal=0,bump=0,scale=60,vary=0,sheen=0,coat=0,emit=0,attr=False,kind=None,color2=None,trans=0,ao=.62):
    if name in M:return M[name]
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];M[name]=m
    b.inputs['Roughness'].default_value=rough;b.inputs['Metallic'].default_value=metal;b.inputs['Coat Weight'].default_value=coat;b.inputs['Coat Roughness'].default_value=.12
    b.inputs['Sheen Weight'].default_value=sheen;b.inputs['Sheen Roughness'].default_value=.4
    c=lin(color);b.inputs['Base Color'].default_value=c
    lum=.2126*c[0]+.7152*c[1]+.0722*c[2]
    if lum<.06 and metal<.5 and not emit and not trans:  # the plain 4% shine of every surface turns black and deep green into grey: dark things keep their colour, and shine only where a light is mirrored
        k_=.18+.82*lum/.06;b.inputs['Specular IOR Level'].default_value=.5*k_;b.inputs['Coat Weight'].default_value=coat*(.35+.65*lum/.06)
    if emit:b.inputs['Emission Color'].default_value=c;b.inputs['Emission Strength'].default_value=emit
    if emit>.5:b.inputs['Base Color'].default_value=(*[q*.22 for q in c[:3]],1)  # what shines is hardly lit from outside: both together burn warm amber out to lemon yellow
    tc=n.new('ShaderNodeTexCoord')
    def noise(s,d=4,vec=None,dist=0):
        t=n.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=s;t.inputs['Detail'].default_value=d;t.inputs['Distortion'].default_value=dist;l.new(vec or tc.outputs['Object'],t.inputs['Vector']);return t.outputs['Fac']
    def ramp(f,stops):
        r=n.new('ShaderNodeValToRGB');e=r.color_ramp.elements
        while len(e)<len(stops):e.new(.5)
        for q,(p,k) in zip(e,stops):q.position=p;q.color=lin(k) if isinstance(k,str) else k
        l.new(f,r.inputs[0]);return r.outputs[0]
    def mapped(s):
        p=n.new('ShaderNodeMapping');p.inputs['Scale'].default_value=s;l.new(tc.outputs['Object'],p.inputs[0]);return p.outputs[0]
    if attr:
        a=n.new('ShaderNodeAttribute');a.attribute_name='Col';l.new(a.outputs['Color'],b.inputs['Base Color'])
        b.inputs['Subsurface Weight'].default_value=.0
    if kind=='marble':
        f=noise(1.1,9,dist=1.6);col=ramp(f,[(.30,color),(.47,color),(.5,color2),(.53,color),(.8,color)]);l.new(col,b.inputs['Base Color'])
    if kind=='veins':
        # polished stone with a few fine cracks
        f=noise(.75,3,dist=.9);l.new(ramp(f,[(.40,color),(.494,color),(.5,color2),(.506,color),(.7,color)]),b.inputs['Base Color'])
    if kind=='wood':
        f=noise(3,6,mapped((1,1,14)) if color2 is None else mapped((14,14,1)),.6);d=tuple(v*.55 for v in c[:3])+(1,);l.new(ramp(f,[(.3,d),(.7,c)]),b.inputs['Base Color'])
    if kind=='stone':
        f=noise(.7,8,dist=.8);g=ramp(f,[(.3,tuple(v*.86 for v in c[:3])+(1,)),(.5,c),(.7,tuple(min(1,v*1.08) for v in c[:3])+(1,))]);l.new(g,b.inputs['Base Color'])
        r=n.new('ShaderNodeMapRange');r.inputs[3].default_value=rough*.7;r.inputs[4].default_value=rough*1.5;l.new(noise(5,5),r.inputs[0]);l.new(r.outputs[0],b.inputs['Roughness'])
    if vary:
        f=noise(scale/6,5);lo=tuple(v*(1-vary) for v in c[:3])+(1,);hi=tuple(min(1,v*(1+vary)) for v in c[:3])+(1,);l.new(ramp(f,[(.3,lo),(.7,hi)]),b.inputs['Base Color'])
    if bump:
        p=n.new('ShaderNodeBump');p.inputs['Strength'].default_value=bump;p.inputs['Distance'].default_value=.02;l.new(noise(scale,3),p.inputs['Height']);l.new(p.outputs[0],b.inputs['Normal'])
    if trans:
        b.inputs['Alpha'].default_value=1-trans
    if ao and not emit and not trans and metal<.5:
        # creases, seams and undersides go deeper in the material's own colour, so they read at room size
        q=n.new('ShaderNodeAmbientOcclusion');q.samples=6;q.inputs['Distance'].default_value=.09;g=n.new('ShaderNodeMapRange');g.inputs[1].default_value=.35;g.inputs[2].default_value=.95;g.inputs[3].default_value=1-ao;g.inputs[4].default_value=1;l.new(q.outputs['AO'],g.inputs[0])
        x=n.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;k=b.inputs['Base Color'];old=k.links[0].from_socket if k.is_linked else None
        if old:l.new(old,x.inputs['A'])
        else:x.inputs['A'].default_value=c
        l.new(g.outputs[0],x.inputs['B']);l.new(x.outputs['Result'],k)
    return m
COL=None
class Item:
    """Everything made while one is open belongs to it; front=True marks what a seated guest is behind."""
    all=[]
    def __init__(s,name,x=0,y=0,rot=4,fp=(1,1)):
        s.name=name;s.objs=[];s.front=set();s.x,s.y,s.rot=x,y,rot;w,d=(fp[1],fp[0]) if rot%4==2 else fp
        a={4:0,2:pi/2,0:pi,6:-pi/2}[rot];s.m=Matrix.Translation((x+(w-1)/2,-(y+(d-1)/2),0))@Matrix.Rotation(a,4,'Z');Item.all.append(s);Item.cur=s
def add(o,m=None,front=False,smooth=True,keep=False):
    bpy.context.scene.collection.objects.link(o) if o.name not in bpy.context.scene.collection.objects else None
    if m:o.data.materials.append(m)
    if smooth and o.type=='MESH':o.data.shade_smooth()
    o.matrix_world=Item.cur.m@o.matrix_world if not keep else o.matrix_world
    Item.cur.objs.append(o)
    if front:Item.cur.front.add(o)
    return o
def mesh(v,f,name='m'):
    d=bpy.data.meshes.new(name);d.from_pydata([tuple(map(float,p)) for p in v],[],f);d.update();return bpy.data.objects.new(name,d)
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0):return Matrix.Translation((x,y,z))@Euler((rx,ry,rz)).to_matrix().to_4x4()
def box(w,d,h,x,y,z,m,r=.03,seg=4,front=False,rz=0,rx=0,ry=0):
    """z is the underside."""
    v=[(sx*w/2,sy*d/2,sz*h/2) for sx in(-1,1) for sy in(-1,1) for sz in(-1,1)]
    o=mesh(v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);o.matrix_world=T(x,y,z+h/2,rx,ry,rz)
    if r:
        b=o.modifiers.new('b','BEVEL');b.width=min(r,w/2.01,d/2.01,h/2.01);b.segments=seg;b.harden_normals=False
        o.modifiers.new('w','WEIGHTED_NORMAL')
    return add(o,m,front)
def slab(w,d,h,rad,x,y,z,m,edge=.03,front=False,rz=0):
    """A flat top with rounded corners."""
    c=[];rad=min(rad,w/2-.001,d/2-.001)
    for cx,cy,a in((w/2-rad,d/2-rad,0),(-w/2+rad,d/2-rad,pi/2),(-w/2+rad,-d/2+rad,pi),(w/2-rad,-d/2+rad,1.5*pi)):
        for i in range(13):t=a+i/12*pi/2;c.append((cx+rad*math.cos(t),cy+rad*math.sin(t)))
    n=len(c);v=[(*p,0) for p in c]+[(*p,h) for p in c];f=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    o=mesh(v,f);o.matrix_world=T(x,y,z,0,0,rz)
    if edge:b=o.modifiers.new('b','BEVEL');b.width=edge;b.segments=4;b.angle_limit=.6;o.modifiers.new('w','WEIGHTED_NORMAL')
    return add(o,m,front)
def soft(w,d,h,x,y,z,m,e=.32,crown=.0,dents=(),front=False,rz=0,rx=0,ry=0,n=64,wrinkle=.0,seam=None):
    """A stuffed cushion: a rounded solid with an optional crown and buttons pulled into it."""
    v=[];f=[];nu,nv=n*2,n
    sg=lambda a,p:math.copysign(abs(a)**p,a)
    for j in range(nv+1):
        ph=-pi/2+pi*j/nv
        for i in range(nu):
            th=2*pi*i/nu;cx=sg(math.cos(ph),e);px=cx*sg(math.cos(th),e*.8);py=cx*sg(math.sin(th),e*.8);pz=sg(math.sin(ph),e*1.7)
            X,Y,Z=px*w/2,py*d/2,pz*h/2
            if pz>0:
                Z+=crown*(1-px*px)*(1-py*py)*pz
                for bx,by,dep,wid in dents:Z-=dep*math.exp(-((X-bx)**2+(Y-by)**2)/(2*wid*wid))
                if wrinkle:Z+=wrinkle*math.sin(X*23+3*math.sin(Y*9))*math.sin(Y*17+2)*(1-px*px*.6)
            v.append((X,Y,Z))
    for j in range(nv):
        for i in range(nu):a=j*nu+i;b=j*nu+(i+1)%nu;f.append((a,b,b+nu,a+nu))
    o=mesh(v,f);o.matrix_world=T(x,y,z+h/2,rx,ry,rz);add(o,m,front)
    if seam:
        pts=[(w/2*1.004*sg(math.cos(t),e*.8),d/2*1.004*sg(math.sin(t),e*.8),0) for t in np.linspace(0,2*pi,97)[:-1]]
        tube(pts,.012,seam,closed=True,mw=T(x,y,z+h/2,rx,ry,rz),front=front)
    return o
def lathe(prof,x,y,z,m,seg=96,flute=0,depth=0,front=False,cap=True):
    """prof: (radius,height) from the bottom up."""
    v=[];f=[];k=len(prof)
    for r,h in prof:
        for i in range(seg):
            a=2*pi*i/seg;rr=r*(1-depth*abs(math.cos(a*flute/2))**4) if flute else r
            v.append((rr*math.cos(a),rr*math.sin(a),h))
    for j in range(k-1):
        for i in range(seg):a=j*seg+i;b=j*seg+(i+1)%seg;f.append((a,b,b+seg,a+seg))
    if cap:f+= [tuple(range(seg-1,-1,-1)),tuple(range((k-1)*seg,k*seg))]
    o=mesh(v,f);o.matrix_world=T(x,y,z);add(o,m,front);o.data.set_sharp_from_angle(angle=.7);return o
def disc(r,h,x,y,z,m,b=.02,seg=128,**k):
    b=min(b,h/2.01);p=[(r-b+b*math.sin(t),b-b*math.cos(t)) for t in np.linspace(0,pi/2,6)]+[(r-b+b*math.cos(t),h-b+b*math.sin(t)) for t in np.linspace(0,pi/2,6)]
    return lathe(p,x,y,z,m,seg,**k)
def tube(pts,r,m,closed=False,mw=None,front=False,res=6,taper=None):
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=res;c.use_fill_caps=True;s=c.splines.new('POLY');s.points.add(len(pts)-1)
    for i,(p,q) in enumerate(zip(s.points,pts)):p.co=(*q,1);p.radius=taper(i/(len(pts)-1)) if taper else 1
    s.use_cyclic_u=closed;s.use_smooth=True;o=bpy.data.objects.new('c',c)
    if mw:o.matrix_world=mw
    return add(o,m,front,smooth=False)
def ball(r,x,y,z,m,**k):
    return lathe([(max(1e-4,r*math.cos(t)),r+r*math.sin(t)) for t in np.linspace(-pi/2,pi/2,33)],x,y,z-r,m,64,cap=False,**k)
def coloured(v,f,c,m,front=False,smooth=True,keep=False):
    """A mesh whose points carry their own colour."""
    o=mesh(v,f);a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT');a.data.foreach_set('color',np.array(c,dtype=np.float32).ravel());return add(o,m,front,smooth,keep)
def blade(V,F,C,base,az,L,W,rise,droop,col,tip,n=12,fold=.18,twist=0):
    """An arching leaf added to a growing list."""
    s=len(V);d=Vector((math.cos(az),math.sin(az),0));side=Vector((-math.sin(az),math.cos(az),0));p=Vector(base);ang=rise
    for i in range(n+1):
        t=i/n;w=W*(math.sin(pi*min(1,t*.93+.07))**.75)*(1-t*.25);u=Vector((0,0,1))*math.cos(ang)+d*-math.sin(ang)
        q=side*math.cos(twist*t)+u*math.sin(twist*t)
        for k in(-1,0,1):
            V.append(tuple(p+q*k*w/2+u*abs(k)*w*fold));g=.0 if k else .12
            C.append(tuple((a*(1-t)+b*t)*(1-g)+g*.0 for a,b in zip(col[:3],tip[:3]))+(1,))
        p=p+(d*math.cos(ang)+Vector((0,0,1))*math.sin(ang))*L/n;ang-=droop/n
    for i in range(n):
        for k in(0,1):a=s+i*3+k;F.append((a,a+1,a+4,a+3))
def leaves(P,N,size,cols,spread=.9):
    """Many small pointed leaves. P: points, N: which way they face."""
    V=[];F=[];C=[]
    for p,nn in zip(P,N):
        n=(Vector(nn)+Vector((R.gauss(0,spread),R.gauss(0,spread),R.gauss(0,spread)))*.55).normalized();a=n.cross(Vector((R.random()-.5,R.random()-.5,R.random()-.2))).normalized();b=n.cross(a);s=size*(.7+R.random()*.7);k=len(V);p=Vector(p)
        V+=[tuple(p-a*s),tuple(p-b*s*.42+n*s*.1),tuple(p+a*s),tuple(p+b*s*.42+n*s*.1),tuple(p-n*s*.06)]
        F+=[(k,k+1,k+4),(k+1,k+2,k+4),(k+2,k+3,k+4),(k+3,k,k+4)];c=lin(R.choice(cols));j=.8+R.random()*.4;C+=[tuple(v*j for v in c[:3])+(1,)]*5
    return V,F,C

def grow(s,first=0):
    """Makes the open item larger about the point it stands on."""
    m=Item.cur.m;g=m@Matrix.Scale(s,4)@m.inverted()
    for o in Item.cur.objs[first:]:o.matrix_world=g@o.matrix_world
def glow(x,y,z,r,c='#ffbe68',a=.42):
    """Soft light in the air round a lamp, in tiles, painted behind the piece."""
    Item.cur.glow.append((x,y,z,r,c,a))
# ---------- upholstery: pads with an exact outline, seams, channels, buttons and stitching
def outline(w,h,rad,n=16):
    """A rounded rectangle, or four radii: back right, back left, front left, front right (seen from above; +y is the back or the top)."""
    rs=[min(r,w/2-.001,h/2-.001) for r in(rad if isinstance(rad,(tuple,list)) else(rad,)*4)];P=[]
    for (sx,sy),a,r in zip(((1,1),(-1,1),(-1,-1),(1,-1)),(0,pi/2,pi,1.5*pi),rs):
        cx,cy=sx*(w/2-r),sy*(h/2-r);P+=[(cx+r*math.cos(a+k/n*pi/2),cy+r*math.sin(a+k/n*pi/2)) for k in range(n+1)]
    Q=[];m=len(P)
    for i in range(m):
        a,b=P[i],P[(i+1)%m];L=math.hypot(b[0]-a[0],b[1]-a[1]);k=max(1,int(L/.02))
        if L>1e-6:Q+=[(a[0]+(b[0]-a[0])*j/k,a[1]+(b[1]-a[1])*j/k) for j in range(k)]
    return Q
def _dist(P,x,y):
    a=np.array(P);b=np.roll(a,-1,0);d=b-a;t=np.clip(((x[...,None]-a[:,0])*d[:,0]+(y[...,None]-a[:,1])*d[:,1])/(d**2).sum(1),0,1);return np.sqrt((x[...,None]-a[:,0]-t*d[:,0])**2+(y[...,None]-a[:,1]-t*d[:,1])**2).min(-1)
def pad(w,d,t,rad,x,y,z,m,crown=.03,round=None,grooves=(),groove=.022,ring=0,buttons=(),tuft=(),folds=(),pinch=0,piping=None,back=True,front=False,rx=0,ry=0,rz=0,button=None,bend=0,sag=0,stitch=None,rings=22,name=None):
    """A stuffed pad lying flat, its middle at z (rx=pi/2 stands it up with its face to -Y; +y is then the top).
    round: how far the edge rolls over; grooves: x places of sewn channels; ring: a seam that far in from the edge; buttons: (x,y);
    folds: ((x,y),(x,y)) sewn creases; pinch: pulls the corners out like a scatter cushion; bend: curves it about its upright axis; sag: a dip where people sit."""
    P=outline(w,d,rad);round=round or min(t*.5,.12)
    if pinch:P=[(px*(1-pinch*(1-abs(2*py/d)**2)),py*(1-pinch*(1-abs(2*px/w)**2))) for px,py in P]
    n=len(P);s=np.concatenate([[0],1-(1-np.linspace(0,1,rings)[1:])**1.9]);B=np.array(P);X=B[None,:,0]*s[:,None];Y=B[None,:,1]*s[:,None];D=_dist(P[::2],X,Y);D[-1]=0
    q=np.clip(D/round,0,1);prof=np.sqrt(1-(1-q)**2);c=crown*(1-(2*X/w)**2).clip(0)*(1-(2*Y/d)**2).clip(0)**.8
    def relief(X,Y):
        r=np.zeros_like(X)
        for g in grooves:r-=groove*np.exp(-np.abs((X-g)/.03)**1.4)
        if ring:r-=groove*.7*np.exp(-np.abs((D-ring)/.02)**1.5)
        for bx,by in list(buttons)+list(tuft):r-=.05*np.exp(-((X-bx)**2+(Y-by)**2)/(2*.045**2))
        for a,b in folds:
            a=np.array(a);b=np.array(b);v=b-a;k=np.clip(((X-a[0])*v[0]+(Y-a[1])*v[1])/(v@v),0,1);r-=groove*np.exp(-((X-a[0]-k*v[0])**2+(Y-a[1]-k*v[1])**2)/.018**2)
        return r-sag*np.exp(-(X/(w*.3))**2-(Y/(d*.32))**2)
    top=(t/2)*prof+(c+relief(X,Y))*q;low=-(t/2)*prof+(-c*.6*q if back else 0);V=[];F=[]
    for Z in(top,low):
        for j in range(rings):V+=[(X[j,i],Y[j,i],Z[j,i]) for i in range(n)]
    V=np.array(V)
    if bend:a=V[:,0]*bend;r=1/bend;V=np.c_[np.sin(a)*(r-V[:,2]*1),V[:,1],V[:,2]*np.cos(a)+(1-np.cos(a))*r]
    R0=rings*n
    for j in range(1,rings):
        for i in range(n):
            k=(i+1)%n;F.append((( j-1)*n+i,j*n+i,j*n+k,(j-1)*n+k) if j>1 else (0,n+i,n+k));F.append((R0+(j-1)*n+k,R0+j*n+k,R0+j*n+i,R0+(j-1)*n+i) if j>1 else (R0,R0+n+k,R0+n+i))
    o=mesh(V,F);w3=o.modifiers.new('w','WELD');w3.merge_threshold=.0004;mw=T(x,y,z,rx,ry,rz);o.matrix_world=mw;add(o,m,front)
    at=lambda px,py:(lambda j:float(V[j][2]))(int(np.argmin((V[:R0,0]-px)**2+(V[:R0,1]-py)**2)))
    if piping:tube([tuple(V[(rings-1)*n+i]) for i in range(0,n,2)],.013,piping,closed=True,mw=mw,front=front,res=3)
    if button:
        for bx,by in buttons:b=ball(.032,0,0,0,button,front=front);b.matrix_world=Item.cur.m@mw@T(bx,by,at(bx,by)+.018)@Matrix.Diagonal((1,1,.6,1))
    if stitch:
        ms,ins=stitch;I=[(px*(1-2*ins/w),py*(1-2*ins/d)) for px,py in P];L=0;k=0
        for i in range(len(I)):
            a=I[i];b=I[(i+1)%len(I)];L+=math.hypot(b[0]-a[0],b[1]-a[1])
            if L>.052:tube([(*a,at(*a)+.004),(*I[(i+2)%len(I)],at(*I[(i+2)%len(I)])+.004)],.007,ms,mw=mw,front=front,res=2);L=0
    return o
_pad=pad
def pad(*a,**k):
    """The pad, noting that its stitching, piping and buttons belong to it, so that they are never sorted in front of a guest without it."""
    n=len(Item.cur.objs);r=_pad(*a,**k);q=Item.cur.objs[n:];kin=Item.cur.__dict__.setdefault('kin',{})
    for o in q[1:]:kin[o]=q[0]
    return r
def extrude(P,h,x,y,z,m,edge=.02,front=False,rx=0,ry=0,rz=0,seg=3):
    """Any flat outline (points, going round to the left) made h thick, with softened edges. rx=pi/2 stands it up facing -Y."""
    n=len(P);o=mesh([(*p,0) for p in P]+[(*p,h) for p in P],[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);o.matrix_world=T(x,y,z,rx,ry,rz)
    if edge:b=o.modifiers.new('b','BEVEL');b.width=edge;b.segments=seg;b.angle_limit=.7;o.modifiers.new('w','WEIGHTED_NORMAL')
    return add(o,m,front)
def ringline(P,r,m,x,y,z,rx=0,ry=0,rz=0,front=False):
    """A thin moulding or piping along an outline."""
    return tube([(*p,0) for p in P],r,m,closed=True,mw=T(x,y,z,rx,ry,rz),front=front,res=3)
def leg(x,y,h,m,r0=.055,r1=.03,foot=None,splay=0,ang=0,front=False):
    """A turned, tapered leg, thicker at the top, with an optional metal foot."""
    o=lathe([(r1,0),(r1*1.02,.004),(r0*.96,h-.01),(r0,h)],0,0,0,m,32,front=front);M0=T(x,y,0)
    if splay:M0=T(x,y,h)@Matrix.Rotation(ang,4,'Z')@Matrix.Rotation(-splay,4,'Y')@Matrix.Rotation(-ang,4,'Z')@T(0,0,-h)
    o.matrix_world=Item.cur.m@M0
    if foot:f=lathe([(r1*1.05,0),(r1*1.12,.004),(r1*1.25,.035),(r1*1.2,.04)],0,0,0,foot,32,front=front);f.matrix_world=Item.cur.m@M0
    return o
# ---------- wrapped backs: tub chairs, barrel chairs, curved booths
def plan(w,d,n=3.2):
    """A round-cornered plan: angle 0 is the back (+y), going to +x. n=2 is a circle or oval, 4 nearly square."""
    def at(a):
        s,c=math.sin(a),math.cos(a);r=1/((abs(s)/(w/2))**n+(abs(c)/(d/2))**n)**(1/n);return r*s,r*c
    return at
def shell(at,a0,a1,z0,top,th,m,lean=.06,flutes=0,flute=.03,rim=None,rimr=.013,endcap=None,front=False,belly=0,step=140,K=30,soft_=.55):
    """An upholstered wall along a plan from angle a0 to a1. top(t,a): height of its upper edge, t from 0 at the back to 1 at the arm's end.
    flutes: sewn channels on the inside, that many round the whole turn; rim: piping along the top; belly: swells the outside."""
    A=max(abs(a0),abs(a1));N=int(step*abs(a1-a0)/(2*pi))*2+6;V=[];F=[];R1=[];E0=[];E1=[]
    for i in range(N+1):
        a=a0+(a1-a0)*i/N;x,y=at(a);x2,y2=at(a+.002);tx,ty=x2-x,y2-y;L=math.hypot(tx,ty);nx,ny=-ty/L,tx/L
        if nx*x+ny*y<0:nx,ny=-nx,-ny
        t=abs(a)/A;H=top(t,a);e=min(1,(1-t)*A/.16) if endcap is None or endcap else 1;w=th*(.62+.38*math.sqrt(max(0,1-(1-e)**2)))
        for k in range(K):
            u=2*pi*k/K;cu,su=math.cos(u),math.sin(u);h=.5+.5*math.copysign(abs(su)**soft_,su);z=z0+(H-z0)*h;off=w*.5*math.copysign(abs(cu)**.75,cu)-w*.5+lean*h
            if cu>0:off+=belly*math.sin(pi*h)
            if cu<0 and flutes:off+=flute*(1-abs(math.sin(a*flutes/2)))**2.2*min(1,h*2.5)*min(1,(1-h)*9+.25)*-1*-1
            V.append((x+nx*off,y+ny*off,z))
        o=-w*.5+lean;R1.append((x+nx*o,y+ny*o,H+.003))
        if i in(0,N):(E0 if i==0 else E1).extend([(x+nx*(-w*.5+lean*q)+tx/L*0,y+ny*(-w*.5+lean*q),z0+(H-z0)*q) for q in np.linspace(.03,1,9)])
    for i in range(N):
        for k in range(K):p=i*K+k;q=i*K+(k+1)%K;F.append((p,p+K,q+K,q))
    F+=[tuple(range(K-1,-1,-1)),tuple(range(N*K,N*K+K))];o=mesh(V,F);add(o,m,front)
    if (F and a1<a0):o.data.flip_normals()
    b=o.modifiers.new('n','WEIGHTED_NORMAL')
    if rim:
        tube(R1,rimr,rim,front=front,res=3)
        for E,a in((E0,a0),(E1,a1)):
            if abs(a)>=A-.001 and A<pi-.05:tube(E,rimr,rim,front=front,res=3)
    return o
def bowl(at,prof,m,front=False,seg=128,cap=True):
    """A turned body on a plan: prof is (share of the plan's size, height) from the bottom up."""
    V=[];F=[];k=len(prof)
    for s,h in prof:V+=[(*(v*s for v in at(2*pi*i/seg)),h) for i in range(seg)]
    for j in range(k-1):
        for i in range(seg):a=j*seg+i;b=j*seg+(i+1)%seg;F.append((a,a+seg,b+seg,b))
    if cap:F+=[tuple(range(seg)),tuple(range(k*seg-1,(k-1)*seg-1,-1))]
    o=mesh(V,F);add(o,m,front);o.data.set_sharp_from_angle(angle=.7);return o
def device():
    """GPU=1: render on the graphics card (OptiX, else CUDA, HIP, Metal or oneAPI). Without it, or without a card, on the processor as before."""
    if not os.environ.get('GPU'):return 'CPU'
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:p.compute_device_type=t
        except TypeError:continue
        p.get_devices();G=[d for d in p.devices if d.type==t]
        if G:
            for d in p.devices:d.use=d.type==t
            bpy.context.scene.cycles.device='GPU';bpy.context.scene.cycles.denoising_use_gpu=True;print('GPU',t,G[0].name,flush=True);return t
    print('GPU asked for, none found: on the processor',flush=True);return 'CPU'

def bring(file,x=0,y=0,z=0,size=1,turn=0,m=None,front=False):
    """Puts a model of your own in: a .glb or .blend file beside design.py, for people who model by hand in Blender. m replaces its materials with one of the hotel's."""
    import inspect
    f=file if os.path.isabs(file) else os.path.join(os.path.dirname(os.path.abspath(inspect.stack()[1].filename)),file);had=set(bpy.data.objects)
    if f.endswith('.glb'):bpy.ops.import_scene.gltf(filepath=f)
    elif f.endswith('.blend'):
        with bpy.data.libraries.load(f) as(a,b):b.objects=a.objects
    else:raise ValueError('bring() takes a .glb or a .blend file')
    bpy.context.view_layer.update();new=[o for o in bpy.data.objects if o not in had];P=T(x,y,z,0,0,turn)@Matrix.Scale(size,4);out=[]
    for o in [o for o in new if o.type=='MESH']:
        w=o.matrix_world.copy();o.parent=None;o.matrix_world=P@w
        if m:o.data.materials.clear()
        out.append(add(o,m,front,smooth=False))
    for o in [o for o in new if o.type!='MESH']:bpy.data.objects.remove(o,do_unlink=True)
    return out
