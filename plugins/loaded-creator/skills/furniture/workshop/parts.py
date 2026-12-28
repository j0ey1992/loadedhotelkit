"""Shared building parts for the furniture sets: moving a group, limbs, cabriole legs, petals, blossoms, leaf clouds, brick walls, rounded rims."""
import random
from kit import *
PET=mat('pt_petal',rough=.62,attr=True)  # petals: a little of their own colour as light, so that shade between them stays pink and not brown
_n=PET.node_tree;_n.links.new(next(q for q in _n.nodes if q.type=='ATTRIBUTE').outputs['Color'],_n.nodes['Principled BSDF'].inputs['Emission Color']);_n.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=.30
def group(n,m):
    g=Item.cur.m@m@Item.cur.m.inverted()
    for o in Item.cur.objs[n:]:o.matrix_world=g@o.matrix_world
def count():return len(Item.cur.objs)
def loop(r,z,m,t=.01,x=0,y=0,n=97):return tube([(x+r*math.cos(a),y+r*math.sin(a),z) for a in np.linspace(0,2*pi,n)[:-1]],t,m,closed=True,res=3)
def curve(P,n=24):
    """A smooth line through the points."""
    P=[Vector(p) for p in P];S=[]
    for i in range(n+1):
        u=i/n*(len(P)-1);k=min(int(u),len(P)-2);t=u-k;a,b,c,d=P[max(0,k-1)],P[k],P[k+1],P[min(len(P)-1,k+2)];S.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return S
def limb(P,r0,r1,m,n=24,wave=0,res=8):S=curve(P,n);tube(S,r0,m,res=res,taper=lambda u:(1+(r1/r0-1)*u)*(1+wave*math.sin(u*17)));return S
def cabriole(x,y,h,m,gold,r=.055,out=.10,top=.0):
    """A curved leg going out to a gold foot; x,y is where it meets the seat."""
    d=Vector((x,y,0)).normalized();p=lambda o,z:(x+d.x*o,y+d.y*o,z);S=curve([p(-.02,h+top),p(.035,h*.80),p(.02,h*.50),p(.01,h*.28),p(out,.07)],22);tube(S,r,m,res=8,taper=lambda u:1.15-.45*u+.1*max(0,u-.8)*5)
    q=p(out+.005,0);lathe([(.0001,0),(r*1.05,0),(r*1.55,r*.55),(r*1.45,r*1.15),(r*.95,r*1.75),(r*.7,r*1.9)],q[0],q[1],0,gold,40)
def petal(V,F,C,M,L,W,c0,c1,lift=.25,cup=.3,notch=.12,nu=6,nv=4,round_=.8):
    """One petal lying along +x from the origin of M, its colour going from c0 at the root to c1 at the tip."""
    b=len(V)
    for i in range(nu+1):
        u=i/nu;w=W*max(.10,math.sin(pi*min(1,(u*.93+.03))**round_))**.7
        for j in range(nv+1):
            v=j/nv*2-1;x=L*u*(1-notch*(1-abs(v))*(u**4))*(1-.10*v*v*u);z=L*(lift*u**1.6+cup*W/L*v*v*.5);p=M@Vector((x,v*w/2,z));V.append(tuple(p));k=u**.8;s=1-.16*(1-abs(v))*(1-u);C.append((*[(a+(e-a)*k)*s for a,e in zip(c0,c1)],1))
    F+=[(b+i*(nv+1)+j,b+(i+1)*(nv+1)+j,b+(i+1)*(nv+1)+j+1,b+i*(nv+1)+j+1) for i in range(nu) for j in range(nv)]
def peony(V,F,C,M,r,cols,rings=((8,1,.18),(7,.74,.36),(5,.46,.60)),W=.80,seed=0):
    """A full flower: rings of petals, each smaller, steeper and lighter than the one under it."""
    q=random.Random(seed)
    for k,(n,s,lift) in enumerate(rings):
        c0,c1=(lin(c)[:3] for c in cols[min(k,len(cols)-1)])
        for i in range(n):a=(i+.5*k+q.uniform(-.06,.06))*2*pi/n;petal(V,F,C,M@Matrix.Translation((0,0,r*.055*k))@Matrix.Rotation(a,4,'Z'),r*s*q.uniform(.96,1.04),r*s*W*2.4*math.sin(pi/n)*1.35,c0,c1,lift*.6,.22)
def blossom(V,F,C,M,r,c0,c1,eye='#ffd24a',n=5):
    a0,a1=(lin(c)[:3] for c in(c0,c1))
    for i in range(n):petal(V,F,C,M@Matrix.Rotation(i*2*pi/n,4,'Z'),r,r*1.15,a0,a1,.22,.25,.16,3,2)
    b=len(V);e=lin(eye)[:3];z=r*.16;V.append(tuple(M@Vector((0,0,z*1.7))));C.append((*e,1))
    for i in range(6):V.append(tuple(M@Vector((r*.24*math.cos(i*pi/3),r*.24*math.sin(i*pi/3),z*.6))));C.append((*[k*.8 for k in e],1))
    F+=[(b,b+1+i,b+1+(i+1)%6) for i in range(6)]
def upon(p,n,spin=0):
    """Stand something at p with its up along n."""
    return Matrix.Translation(p)@Vector(n).to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(spin,4,'Z')
def cloud(V,F,C,x,y,z,r,h,pal,core,q,L=(.085,.14),dens=1500,wide=.30):
    """A flat-bottomed cloud of leaves lying like roof tiles, lighter towards the top; pal: (dark, light) pairs, the last one for the sunlit top."""
    o=ball(1,0,0,0,core);o.matrix_world=Item.cur.m@Matrix.Translation((x,y,z-h*.80))@Matrix.Diagonal((r*.86,r*.86,h*.80,1))
    for i in range(int(dens*r*r/.2)):
        u=q.uniform(-.75,1);a=q.uniform(0,6.28);s=math.sqrt(max(0,1-u*u));nm=Vector((s*math.cos(a),s*math.sin(a),u));e=q.uniform(.88,1.06);p=Vector((x+r*e*nm.x,y+r*e*nm.y,z+h*e*nm.z));N=Vector((nm.x/r,nm.y/r,nm.z/h)).normalized()
        g=Vector((math.cos(a+q.uniform(-.7,.7)),math.sin(a+q.uniform(-.7,.7)),-.25));t=((g-N*g.dot(N)).normalized()+N*q.uniform(.15,.5)).normalized();sd=t.cross(N).normalized();l=q.uniform(*L);w=l*wide;c0,c1=pal[(len(pal)-1 if u>.45 and q.random()<.45 else q.randrange(len(pal)-1))];k=min(1,max(0,.35+.55*max(0,u)+q.uniform(-.15,.15)));cc=[a_+(b_-a_)*k for a_,b_ in zip(lin(c0)[:3],lin(c1)[:3])];b=len(V)
        V.extend([tuple(p),tuple(p+t*l*.45+sd*w+N*.012),tuple(p+t*l),tuple(p+t*l*.45-sd*w+N*.012)]);C.extend([(*[j*.75 for j in cc],1),(*cc,1),(*[min(1,j*1.3) for j in cc],1),(*cc,1)]);F.append((b,b+1,b+2,b+3))
def rr(w,d,r,k=24):
    """A rounded rectangle with always the same number of points."""
    r=min(r,w/2-.001,d/2-.001);return [(sx*(w/2-r)+r*math.cos(a+i*pi/2/k),sy*(d/2-r)+r*math.sin(a+i*pi/2/k)) for (sx,sy),a in zip(((1,1),(-1,1),(-1,-1),(1,-1)),(0,pi/2,pi,1.5*pi)) for i in range(k+1)]
def rim(W,D,R,prof,m,x=0,y=0,close=False):
    """A moulding run round a rounded rectangle; prof: (how far in, height) from outside bottom, over the top, to the inside."""
    L=[rr(W-2*i,D-2*i,max(.02,R-i)) for i,z in prof];n=len(L[0]);V=[(p[0]+x,p[1]+y,z) for P,(i,z) in zip(L,prof) for p in P];K=len(prof);return add(mesh(V,[(k*n+i,k*n+(i+1)%n,(k+1)%K*n+(i+1)%n,(k+1)%K*n+i) for k in range(K if close else K-1) for i in range(n)]),m)
def bricks(P,rows,size,t,mats,q,x=0,y=0,gap=.006,edge=.010,grout=None):
    """Glazed bricks laid round a closed line P (going left), rows: [(z0,z1)], every other row half a brick on; t: how far they stand out."""
    P=[Vector((*p,0)) for p in P];n=len(P);D=[0]
    for i in range(n):D.append(D[-1]+(P[(i+1)%n]-P[i]).length)
    T_=D[-1];N=max(3,round(T_/size))
    def at(s):
        s%=T_;i=max(0,min(n-1,int(np.searchsorted(D,s,'right'))-1));a,b=P[i],P[(i+1)%n];d=(b-a);l=d.length or 1;return a+d*((s-D[i])/l),Vector((d.y,-d.x,0))/l
    for r,(z0,z1) in enumerate(rows):
        for k in range(N):
            s0=(k+.5*(r%2))*T_/N+gap/2;s1=s0+T_/N-gap;V=[]
            for s in np.linspace(s0,s1,5):
                p,o=at(s)
                for z in(z0+gap/2,z1-gap/2):V+=[(p.x+x-o.x*.02,p.y+y-o.y*.02,z),(p.x+x+o.x*t,p.y+y+o.y*t,z)]
            F=[(0,1,3,2),(16,18,19,17)]+[f for i in range(4) for f in((i*4,i*4+4,i*4+5,i*4+1),(i*4+2,i*4+3,i*4+7,i*4+6),(i*4+1,i*4+5,i*4+7,i*4+3),(i*4,i*4+2,i*4+6,i*4+4))];o=mesh(V,F);b=o.modifiers.new('b','BEVEL');b.width=edge;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.8;add(o,mats[q.randrange(len(mats))])
def egg(rx,ry,rz,x,y,z,m,M=Matrix()):
    """A ball stretched to three radii, its middle at x,y,z."""
    o=ball(1,0,0,0,m);o.matrix_world=Item.cur.m@Matrix.Translation((x,y,z))@M@Matrix.Diagonal((rx,ry,rz,1))@Matrix.Translation((0,0,-1));return o
def split(V,F,part,m):
    """One smooth shape made as several objects, so that the studio can lay each part before or behind the guest; part(i): which object face i goes to. The shading runs on over the joins."""
    w=mesh(V,F);w.data.shade_smooth();w.data.update();N=[tuple(v.normal) for v in w.data.vertices];bpy.data.objects.remove(w);G={}
    for i,f in enumerate(F):G.setdefault(part(i),[]).append(f)
    out=[]
    for k in sorted(G):
        used=sorted({v for f in G[k] for v in f});at={v:i for i,v in enumerate(used)};o=add(mesh([V[v] for v in used],[tuple(at[v] for v in f) for f in G[k]]),m);o.data.normals_split_custom_set_from_vertices([N[v] for v in used]);out.append(o)
    return out
def oval(V,F,C,p,az,el,L,W,c0,c1,rib=None,droop=.22,fold=.16,twist=0):
    """A clean broad leaf from p: az where it points, el how steeply it rises, W its full width. One half is lit, one is deep; a pale rib runs down it."""
    M=Matrix.Translation(p)@Matrix.Rotation(az,4,'Z')@Matrix.Rotation(-el,4,'Y')@Matrix.Rotation(twist,4,'X');nu,nv=14,8;a,b=lin(c0)[:3],lin(c1)[:3];st=.10;mid=lambda u:-droop*L*u*u
    for s in(-1,1):
        o=len(V)
        for i in range(nu+1):
            u=i/nu;w=W/2*max(0,math.sin(pi*min(1,u**.86)))**.72
            for j in range(nv+1):v=j/nv;k=(.35+.65*v**1.5)*(.72 if s<0 else 1);V.append(tuple(M@Vector((L*(st+u*(1-st)),s*v*w,mid(st+u*(1-st))+fold*v*w-.10*w*v*v*v))));C.append((*[x+(y-x)*k for x,y in zip(a,b)],1))
        F+=[(o+i*(nv+1)+j,o+(i+1)*(nv+1)+j,o+(i+1)*(nv+1)+j+1,o+i*(nv+1)+j+1)[::s] for i in range(nu) for j in range(nv)]
    if rib is not None:tube([M@Vector((L*u,0,mid(u)+.004)) for u in np.linspace(0,.96,10)],.0105,rib,res=3,taper=lambda u:1.1-.75*u)
def roundly(n,x=None,y=0,z=0):
    """What was made since count()==n belongs to a globe with its middle at x,y,z (left out: each part has its own middle): when sizes.tsv stretches the piece, it stays round."""
    Item.cur.__dict__.setdefault('round',[]).extend((o,None if x is None else (x,y,z)) for o in Item.cur.objs[n:])
