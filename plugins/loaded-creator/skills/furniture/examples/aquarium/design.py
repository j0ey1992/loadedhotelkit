"""An aquarium on a walnut cabinet, two tiles wide. State 0: the water rests, deep teal. State 1: the lamp over the water is on and the whole tank shines.
The tank has glass on all four sides, so there is something to see in every turn."""
from kit import *
import parts as p
WALNUT=mat('walnut','#5c2814',.26,coat=.8,vary=.2,scale=28);PANEL=mat('panel','#8a3f1a',.26,coat=.7,vary=.2,scale=24);DARK=mat('dark','#33191a',.32,coat=.6);BRASS=mat('brass','#dca04c',.24,1)
GLASS=mat('glass','#d8fbff',.05,coat=1,trans=.96);LAMP=mat('lamp','#fff3cf',.4,emit=2.2);LAMP0=mat('lamp0','#e9e2cf',.4)
def water(name,low,high,shine):
    """The far walls of the water: seen from the inside only, and only a breath of colour on the side near us."""
    m=mat(name,low,.6,emit=shine);n=m.node_tree.nodes;l=m.node_tree.links;b=n['Principled BSDF'];b.inputs['Specular IOR Level'].default_value=0
    t=n.new('ShaderNodeTexCoord');s=n.new('ShaderNodeSeparateXYZ');r=n.new('ShaderNodeValToRGB');r.color_ramp.elements[0].color=lin(low);r.color_ramp.elements[1].color=lin(high);l.new(t.outputs['Generated'],s.inputs[0]);l.new(s.outputs['Z'],r.inputs[0]);l.new(r.outputs[0],b.inputs['Emission Color'])
    g=n.new('ShaderNodeNewGeometry');c=n.new('ShaderNodeLightPath');k=n.new('ShaderNodeMath');k.operation='MULTIPLY';l.new(g.outputs['Backfacing'],k.inputs[0]);l.new(c.outputs['Is Camera Ray'],k.inputs[1]);h=n.new('ShaderNodeMapRange');h.inputs['To Min'].default_value=.10;l.new(g.outputs['Backfacing'],h.inputs[0]);l.new(h.outputs[0],k.inputs[0]);l.new(k.outputs[0],b.inputs['Alpha']);return m
DEEP=(water('deep0','#07485a','#13808e',.62),water('deep1','#0678a6','#2fd9dc',.95))
FILM=(mat('film0','#4fc4c6',.08,coat=1,trans=.72),mat('film1','#b8fff2',.08,coat=1,trans=.62,emit=.45))
def pair(name,c,on=.38,**k):return mat(name+'0',c,.42,emit=.06,**k),mat(name+'1',c,.42,emit=on,**k)
FISH=pair('fish','#ff5608',.22);FIN=pair('fin','#ffb020',.25);GOLD=pair('gold','#ffd23a');VIOLET=pair('violet','#7b3fd0');PALE=pair('pale','#fff2dc');EYE=mat('eye','#101018',.15,coat=1)
SAND=pair('sand','#d9a55a',.10,bump=.3,scale=60);ROCK=pair('rock','#b9aaa6',.10,bump=.35,scale=14);CORAL=pair('coral','#ee2f6c',.2);WEED=pair('weed','#1f9a3c',.15);WEED2=pair('weed2','#7ccc2c',.15)
def fish(x,y,z,L,turn,s,body,fin,tilt=0):
    """One plump fish, L long, looking along +x before it is turned."""
    n=p.count();p.egg(L*.33,L*.15,L*.23,0,0,0,body[s]);P=lambda q:[(a*L,b*L) for a,b in q];t=.05*L
    extrude(P([(-.24,0),(-.36,-.07),(-.60,-.27),(-.53,0),(-.60,.27),(-.36,.07)]),t,0,t/2,0,fin[s],.004,rx=pi/2)
    extrude(P([(.12,.17),(-.02,.36),(-.22,.30),(-.20,.10)]),t,0,t/2,0,fin[s],.004,rx=pi/2);extrude(P([(-.18,-.10),(-.16,-.31),(.02,-.29),(.06,-.17)]),t,0,t/2,0,fin[s],.004,rx=pi/2)
    for q in(-1,1):
        p.egg(L*.055,L*.03,L*.055,L*.20,q*L*.105,L*.05,PALE[s]);p.egg(L*.034,L*.025,L*.034,L*.212,q*L*.123,L*.05,EYE)
        p.egg(L*.09,L*.022,L*.055,-L*.03,q*L*.145,-L*.05,fin[s])
    p.group(n,T(x,y,z,0,tilt,turn))
def door(w,h,x,z,face,knob=0,slats=0):
    """A framed panel on a side of the cabinet; face: which way it looks (0 front, 1 right, 2 back, 3 left)."""
    n=p.count();box(w,.045,h,0,0,0,WALNUT,.014);p_=outline(w-.12,h-.12,.035);extrude(p_,.03,0,-.012,h/2,PANEL,.012,rx=pi/2);ringline(p_,.0095,BRASS,0,-.024,h/2,rx=pi/2)
    for i in range(slats):box(w-.24,.024,.026,0,-.045,h/2-.105+i*.21/(slats-1)-.013,DARK,.008)
    if knob:ball(.031,knob*(w/2-.035),-.052,h/2,BRASS)
    d=(.41,.92,.41,.92)[face];p.group(n,Matrix.Rotation(face*pi/2,4,'Z')@T(x,-d,z))
def make(state):
    s=state
    # the cabinet: feet, plinth, body, doors, a moulded top
    for x in(-.84,.84):
        for y in(-.33,.33):lathe([(.05,0),(.062,.012),(.062,.04),(.04,.06),(.058,.10)],x,y,0,BRASS,48)
    slab(1.90,.86,.075,.05,0,0,.09,DARK,.018);box(1.84,.80,.45,0,0,.16,WALNUT,.02)
    for x in(-.455,.455):door(.88,.42,x,.175,0,knob=1 if x<0 else -1);door(.88,.42,x,.175,2,slats=4)
    door(.76,.42,0,.175,1);door(.76,.42,0,.175,3)
    slab(1.94,.90,.065,.055,0,0,.605,WALNUT,.02);ringline(outline(1.90,.86,.05),.013,BRASS,0,0,.612)
    # the tank: sand, water, glass, brass corners, a walnut rim
    z0,z1,W,D=.67,1.66,1.80,.76;slab(W,D,.05,.03,0,0,z0,BRASS,.012);box(W-.05,D-.05,.09,0,0,z0+.03,SAND[s],.02)
    box(W-.04,D-.04,z1-z0-.09,0,0,z0+.045,DEEP[s],0);box(W-.05,D-.05,.006,0,0,z1-.075,FILM[s],0);box(W-.012,D-.012,z1-z0-.04,0,0,z0+.04,GLASS,.01)
    for x in(-1,1):
        for y in(-1,1):tube([(x*(W/2-.012),y*(D/2-.012),z0+.02),(x*(W/2-.012),y*(D/2-.012),z1)],.021,BRASS)
    p.rim(W+.05,D+.05,.05,[(0,z1-.045),(0,z1+.03),(.014,z1+.045),(.06,z1+.045),(.072,z1+.03),(.072,z1-.045)],WALNUT,close=True);ringline(outline(W+.052,D+.052,.05),.0095,BRASS,0,0,z1-.03)
    # the lamp: a slim bar over the water, resting on the rim at both ends
    box(1.86,.13,.05,0,0,z1+.05,DARK,.02);box(1.60,.10,.022,0,0,z1+.033,LAMP if s else LAMP0,.006);box(1.5,.022,.012,0,0,z1+.096,BRASS,.005)
    for x in(-.86,.86):box(.06,.16,.065,x,0,z1+.042,BRASS,.014)
    # what lives in it: a stone arch, coral, broad weed, four fish
    for i in range(9):  # nine separate stones, so it reads as built and not as a hose
        a=pi*i/8;box(.15,.20,.115 if i%2 else .13,.02+.25*math.cos(a),.07,.80+.27*math.sin(a)-.06,ROCK[s],.028,ry=-a)
    p.egg(.13,.11,.09,.42,-.02,.79,ROCK[s]);p.egg(.11,.10,.07,-.40,.0,.78,ROCK[s])
    for a,b in(((.66,.12,.74),(.64,.12,1.34)),((.65,.12,.92),(.79,.06,1.22)),((.65,.12,.98),(.49,.16,1.24)),((.72,.09,1.08),(.80,.14,1.36)),((.57,.14,1.12),(.55,.20,1.36))):p.limb([a,((a[0]+b[0])/2+(.03 if b[0]>a[0] else -.03),(a[1]+b[1])/2,(a[2]+b[2])/2),b],.044,.034,CORAL[s]);ball(.040,*b,CORAL[s])
    for i,(x,y,h,lean) in enumerate(((-.76,.10,.66,.06),(-.64,.20,.78,-.04),(-.62,.0,.46,.07),(-.78,-.10,.40,-.02),(.42,.24,.44,.03))):
        P=[(.0,0),(.06,h*.25),(.04+lean*.5,h*.5),(.065+lean,h*.75),(lean,h),(-.055+lean,h*.75),(-.065+lean*.5,h*.5),(-.045,h*.25)];C=p.curve([(*q,0) for q in P+P[:1]],40)[:-1];extrude([(q.x,q.y) for q in C],.022,x,y,.75,(WEED,WEED2)[i%2][s],.005,rx=pi/2,rz=.5)
    fish(-.42,-.03,1.20,.50,.12,s,FISH,FIN,-.12);fish(.32,-.10,1.24,.40,pi-.15,s,FISH,FIN,.06);fish(.02,.20,1.26,.34,.2,s,GOLD,PALE);fish(.05,-.08,.90,.27,pi+.1,s,VIOLET,GOLD)
    for x,y,q,c in((-.56,-.24,.05,ROCK),(-.46,-.27,.035,CORAL),(-.06,-.28,.045,ROCK),(.02,.29,.05,ROCK),(-.12,.27,.035,CORAL),(.74,-.22,.05,ROCK)):p.egg(q*1.3,q,q*.7,x,y,.80,c[s])
    for x,y,z,r in((-.02,-.12,1.36,.020),(.01,-.13,1.45,.026),(-.02,-.11,1.54,.030)):ball(r,x,y,z,PALE[s])
    if s:glow(0,0,1.2,1.6,'#58e6e0',.40)
