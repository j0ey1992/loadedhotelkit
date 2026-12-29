"""A piece of furniture written as plain data instead of Python: design.json beside piece.json, with a design.py of one line (see load).
Everything is checked before a single shape is made: known shapes, known fields, numbers inside their limits. Nothing in it can run.

{"materials":{"cloth":{"color":"#d4643f","rough":0.55,"bump":0.16,"scale":70,"sheen":0.2}},
 "parts":[{"shape":"pad","size":[0.9,0.76,0.23],"corner":0.12,"at":[0,0,0.435],"m":"cloth"},
          {"mirror":"x","parts":[{"shape":"leg","height":0.2,"at":[0.4,-0.3,0],"m":"wood"}]}]}
"""
import json,math,os,re
class Wrong(Exception):pass
MOST=420          # shapes in one state, after everything is repeated
def num(lo,hi):
    def f(v,w):
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not lo<=v<=hi:raise Wrong(f'{w} must be a number from {lo} to {hi}')
        return float(v)
    f.says=f'{lo} to {hi}';return f
def whole(lo,hi):
    def f(v,w):
        if isinstance(v,bool) or not isinstance(v,int) or not lo<=v<=hi:raise Wrong(f'{w} must be a whole number from {lo} to {hi}')
        return v
    f.says=f'whole, {lo} to {hi}';return f
def lot(one,lo,hi,says=None):
    def f(v,w):
        if not isinstance(v,list) or not lo<=len(v)<=hi:raise Wrong(f'{w} must be a list of {lo}'+(f' to {hi}' if hi!=lo else ''))
        return [one(q,f'{w}[{i}]') for i,q in enumerate(v)]
    f.says=says or f'list of {lo}'+(f' to {hi}' if hi!=lo else '');return f
def yes(v,w):
    if not isinstance(v,bool):raise Wrong(f'{w} must be true or false')
    return v
yes.says='true or false'
def tint(v,w):
    if not isinstance(v,str) or not re.fullmatch(r'#[0-9a-fA-F]{6}',v):raise Wrong(f'{w} must be a colour like #d4643f')
    return v
tint.says='colour'
def stuff(v,w):
    if not isinstance(v,str) or not 1<=len(v)<=24:raise Wrong(f'{w} must name a material')
    return v
stuff.says='material'
def pick(*a):
    def f(v,w):
        if v not in a:raise Wrong(f'{w} must be one of: '+', '.join(a))
        return v
    f.says=' | '.join(a);return f
def corner(v,w):return lot(size0,4,4)(v,w) if isinstance(v,list) else size0(v,w)
corner.says='number, or four: back right, back left, front left, front right'
place=num(-4,5);size=num(.004,6);size0=num(0,6);thin=num(.002,1)
xyz=lot(place,3,3,'[x,y,z]');xy=lot(place,2,2,'[x,y]')
line=lot(xyz,2,80,'points [x,y,z]');flat=lot(xy,3,160,'points [x,y], going round to the left')
wdh=lot(size,3,3,'[width,depth,height]');wd=lot(size,2,2,'[width,depth]')
# shape: (what it is, {field:(check, start value; ... = has to be given)})
SHAPES={
 'box':('A block with rounded edges. It stands on at.',{'size':(wdh,...),'round':(size0,.03)}),
 'slab':('A top or plinth with round corners seen from above. It stands on at.',{'size':(wdh,...),'corner':(size0,.05),'edge':(size0,.02)}),
 'disc':('A round plate. It stands on at.',{'radius':(size,...),'height':(size,...),'edge':(size0,.02)}),
 'ball':('A ball, or an egg with three radii. at is its middle.',{'radius':(lambda v,w:lot(size,3,3)(v,w) if isinstance(v,list) else size(v,w),...)}),
 'lathe':('A profile turned round: vases, feet, columns, shades. Points [radius,height] from the bottom up.',{'profile':(lot(lot(size0,2,2,'[radius,height]'),2,60),...),'closed':(yes,True),'flutes':(whole(0,48),0),'depth':(num(0,.5),0)}),
 'tube':('A round bar along points.',{'points':(line,...),'radius':(thin,...),'end':(thin,None),'smooth':(yes,False),'closed':(yes,False)}),
 'plate':('Any flat outline, thick upwards. turn [90,0,0] stands it up, facing front: y becomes its height, thickness grows towards the front.',{'outline':(flat,None),'size':(wd,None),'corner':(corner,.05),'thick':(size,...),'edge':(size0,.015),'smooth':(yes,False)}),
 'trim':('A round moulding along an outline; same turning as plate.',{'outline':(flat,None),'size':(wd,None),'corner':(corner,.05),'radius':(thin,.012),'smooth':(yes,False)}),
 'pad':('A stuffed cushion lying flat. at is its middle. turn [90,0,0] stands it up, facing front.',{'size':(wdh,...),'corner':(corner,.1),'crown':(num(0,.2),.03),'round':(size,None),'channels':(lot(place,0,24,'x places of sewn channels'),[]),'buttons':(lot(xy,0,40,'[x,y] each'),[]),'button':(stuff,None),'folds':(lot(lot(xy,2,2),0,24,'two points [x,y] each'),[]),'ring':(size0,0),'piping':(stuff,None),'stitch':(stuff,None),'pinch':(num(0,.2),0),'sag':(num(0,.08),0),'bend':(num(-2,2),0)}),
 'leg':('A turned, tapered leg. It stands on at.',{'height':(size,...),'top':(thin,.055),'bottom':(thin,.03),'foot':(stuff,None),'splay':(num(0,40),0),'towards':(num(-360,360),0)}),
 'back':('An upholstered wall round a curved seat: tub chairs, booths. Angle 0 is behind, going to the right.',{'size':(wd,...),'square':(num(2,8),3.2),'from':(num(-180,180),-120),'to':(num(-180,180),120),'bottom':(place,.2),'top':(num(.05,4),1),'arms':(num(.05,4),None),'thick':(size,.14),'lean':(num(-.3,.4),.06),'flutes':(whole(0,60),0),'flute':(num(0,.1),.03),'belly':(num(0,.2),0),'rim':(stuff,None)}),
 'rim':('A moulding run round a rounded rectangle, as on trays and tanks. Points [how far in, height] from outside bottom, over the top, to the inside.',{'size':(wd,...),'corner':(size0,.05),'profile':(lot(lot(num(-1,3),2,2),2,24),...),'closed':(yes,True)}),
 'leaf':('A clean broad leaf from at. rise is how steeply it goes up, in degrees.',{'length':(size,...),'width':(size,...),'towards':(num(-360,360),0),'rise':(num(-90,90),45),'droop':(num(-1,2),.3),'dark':(tint,'#12602f'),'light':(tint,'#3fae4d'),'rib':(stuff,None)}),
 'foliage':('A cloud of small leaves round at: hedges, topiary, tree tops.',{'radius':(size,...),'height':(size,...),'dark':(tint,'#12502a'),'light':(tint,'#4fae4a'),'leaf':(num(.03,.4),.11),'seed':(whole(0,999),3)}),
 'flower':('A flower at at, looking up. kind full is a peony, open has five petals. height puts it on a green stem.',{'radius':(size,...),'height':(size0,0),'inside':(tint,'#a3204f'),'outside':(tint,'#ff8fb4'),'kind':(pick('full','open'),'full'),'seed':(whole(0,999),0)}),
 'bricks':('Glazed bricks round a rounded rectangle. Put a slab inside for the joints.',{'size':(wd,...),'corner':(size0,.05),'bottom':(place,...),'top':(place,...),'rows':(whole(1,16),4),'length':(size,.2),'out':(num(.005,.2),.03),'gap':(num(.002,.05),.008),'seed':(whole(0,999),1)}),
 'light':('Soft light in the air round a lamp, painted behind the piece. It is not a material.',{'radius':(num(.1,3),1),'color':(tint,'#ffbe68'),'strength':(num(.05,.8),.42)}),
}
COMMON={'m':'material','at':'[x,y,z]','turn':'degrees about x, y, z','states':'only in these states, such as [1]','guest':'front or behind: always before or behind a seated guest'}
GROUPS={'mirror':'x, y or xy: the parts and their mirror images','repeat':'{"times":5,"step":[0.2,0,0],"spin":0}: each copy moves on by step and turns about the middle by spin degrees','move':'{"at":[x,y,z],"turn":[rx,ry,rz],"scale":1}','parts':'the parts inside'}
FINISH={'color':tint,'rough':num(0,1),'metal':num(0,1),'bump':num(0,1),'scale':num(1,300),'vary':num(0,.6),'sheen':num(0,1),'coat':num(0,1),'emit':num(0,6),'see_through':num(0,.98),'kind':pick('marble','veins','wood','stone'),'color2':tint}
def guide():
    show=lambda f:getattr(f,'says','number or [x,y,z] radii')
    return '\n'.join(f'- {n}: {t} '+'; '.join(f'{k} ({show(c)}'+('' if d is ... else f', {json.dumps(d)}' if d not in(None,[]) else ', optional')+')' for k,(c,d) in fields.items()) for n,(t,fields) in SHAPES.items())+'\nEvery shape also takes: '+'; '.join(f'{k}: {v}' for k,v in COMMON.items())+'.\nInstead of a shape, a part can be a group: '+'; '.join(f'{k}: {v}' for k,v in GROUPS.items())+'.\nMaterials: '+'; '.join(f'{k} ({show(c)})' for k,c in FINISH.items())+'.'
def check(d,states=1):
    """Everything that is wrong, or nothing. Returns the clean design as the second value."""
    bad=[];out={'materials':{},'parts':[]}
    def note(f,*a):
        try:return f(*a)
        except Wrong as e:
            if len(bad)<12:bad.append(str(e))
    if not isinstance(d,dict):return ['the design must be an object with materials and parts'],out
    for k in d:
        if k not in('materials','parts'):bad.append(f'unknown field {str(k)[:30]}: a design has materials and parts')
    ms=d.get('materials')
    if not isinstance(ms,dict) or not 1<=len(ms)<=24:bad.append('materials must hold 1 to 24 of them');ms={}
    for n,m in ms.items():
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,23}',str(n)) or not isinstance(m,dict):bad.append(f'material {str(n)[:30]}: letters, numbers and dashes for its name, an object for its look');continue
        q=out['materials'][n]={}
        for k,v in m.items():
            if k not in FINISH:bad.append(f'material {n}: unknown field {str(k)[:30]}. Known: '+', '.join(FINISH));continue
            q[k]=note(FINISH[k],v,f'material {n}: {k}')
        if 'color' not in m:bad.append(f'material {n}: color is missing')
        if m.get('kind') in('marble','veins') and 'color2' not in m:bad.append(f'material {n}: {m["kind"]} needs color2 for its veins')
    def known(v,w):
        if v not in out['materials']:raise Wrong(f'{w}: there is no material {str(v)[:30]}')
        return v
    def parts(l,w,deep,times):
        if not isinstance(l,list) or not 1<=len(l)<=300:raise Wrong(f'{w} must be a list of 1 to 300 parts')
        if deep>4:raise Wrong(f'{w}: groups go at most four deep')
        n=0;r=[]
        for i,p in enumerate(l):
            q=note(part,p,f'{w}[{i}]',deep,times)
            if q:n+=q[1];r.append(q[0])
        return r,n
    def common(p,w,q):
        if 'states' in p:q['states']=lot(whole(0,states-1),1,4)(p['states'],w+'.states')
        if 'guest' in p:q['guest']=pick('front','behind')(p['guest'],w+'.guest')
    def part(p,w,deep,times):
        if not isinstance(p,dict):raise Wrong(f'{w} must be an object')
        if 'parts' in p:
            for k in p:
                if k not in(*GROUPS,'states','guest'):raise Wrong(f'{w}: a group has no {str(k)[:30]}')
            q={};k=1;common(p,w,q)
            if 'mirror' in p:q['mirror']=pick('x','y','xy')(p['mirror'],w+'.mirror');k*=4 if q['mirror']=='xy' else 2
            if 'repeat' in p:
                r=p['repeat']
                if not isinstance(r,dict) or set(r)-{'times','step','spin'}:raise Wrong(f'{w}.repeat takes times, step and spin')
                q['repeat']={'times':whole(1,60)(r.get('times'),w+'.repeat.times'),'step':xyz(r.get('step',[0,0,0]),w+'.repeat.step'),'spin':num(-360,360)(r.get('spin',0),w+'.repeat.spin')};k*=q['repeat']['times']
            if 'move' in p:
                r=p['move']
                if not isinstance(r,dict) or set(r)-{'at','turn','scale'}:raise Wrong(f'{w}.move takes at, turn and scale')
                q['move']={'at':xyz(r.get('at',[0,0,0]),w+'.move.at'),'turn':lot(num(-360,360),3,3)(r.get('turn',[0,0,0]),w+'.move.turn'),'scale':num(.05,5)(r.get('scale',1),w+'.move.scale')}
            if times*k>MOST:raise Wrong(f'{w}: too many copies')
            q['parts'],n=parts(p['parts'],w+'.parts',deep+1,times*k);return q,n*k
        s=p.get('shape')
        if s not in SHAPES:raise Wrong(f'{w}: unknown shape {str(s)[:30]}. Known: '+', '.join(SHAPES))
        f=SHAPES[s][1];q={'shape':s,'at':xyz(p.get('at',[0,0,0]),w+'.at'),'turn':lot(num(-360,360),3,3)(p.get('turn',[0,0,0]),w+'.turn')};common(p,w,q)
        for k in p:
            if k not in f and k not in('shape',*COMMON):raise Wrong(f'{w}: {s} has no {str(k)[:30]}. It has: '+', '.join(f))
        for k,(c,start) in f.items():
            if k in p:q[k]=c(p[k],f'{w}.{k}')
            elif start is ...:raise Wrong(f'{w}: {s} needs {k}')
            else:q[k]=start
            if c is stuff and q[k] is not None:known(q[k],f'{w}.{k}')
        if s in('plate','trim') and (q['outline'] is None)==(q['size'] is None):raise Wrong(f'{w}: {s} needs either outline or size')
        if s=='bricks' and q['top']<=q['bottom']:raise Wrong(f'{w}: top must be above bottom')
        if s=='back' and q['to']-q['from']<20:raise Wrong(f'{w}: to must be at least 20 degrees past from')
        if s not in('light','leaf','flower'):q['m']=known(stuff(p.get('m'),f'{w}.m of this {s}'),w+'.m')
        return q,1
    got=note(parts,d.get('parts'),'parts',0,1)
    if got:
        out['parts']=got[0]
        if got[1]>MOST:bad.append(f'{got[1]} shapes after repeating; {MOST} is the most')
    return bad,out
def make_from(d):
    """The design as a make(state) for the studio."""
    from kit import mat,box,slab,disc,ball,lathe,tube,extrude,outline,ringline,leg,pad,plan,shell,glow,coloured,lin,T,Item,Vector,Matrix,np
    import parts as P,random
    rad=math.radians
    def stuffs():return {n:mat(n,**{{'see_through':'trans'}.get(k,k):v for k,v in m.items()}) for n,m in d['materials'].items()}
    def shape(p,M,W):
        s=p['shape'];g=lambda k:M.get(p.get(k)) if p.get(k) else None;m=g('m');n=P.count();x,y,z=p['at'];t=[rad(a) for a in p['turn']]
        def line_(k='outline'):
            if p[k] is None:return outline(*p['size'],tuple(p['corner']) if isinstance(p['corner'],list) else p['corner'])
            return [(q.x,q.y) for q in P.curve([(*a,0) for a in p[k]+p[k][:1]],min(240,len(p[k])*6))[:-1]] if p['smooth'] else [tuple(a) for a in p[k]]
        if s=='light':
            q=W@Vector((x,y,z));glow(q.x,q.y,q.z,p['radius'],p['color'],p['strength']);return
        if s=='box':box(*p['size'],0,0,0,m,r=p['round'])
        elif s=='slab':slab(*p['size'],p['corner'],0,0,0,m,edge=min(p['edge'],p['size'][2]/2.01))
        elif s=='disc':disc(p['radius'],p['height'],0,0,0,m,b=min(p['edge'],p['radius']/2))
        elif s=='ball':P.egg(*(p['radius'] if isinstance(p['radius'],list) else [p['radius']]*3),0,0,0,m)
        elif s=='lathe':lathe([(max(1e-4,r),h) for r,h in p['profile']],0,0,0,m,cap=p['closed'],flute=p['flutes'],depth=p['depth'])
        elif s=='tube':
            q=P.curve(p['points']+(p['points'][:1] if p['closed'] else []),min(160,len(p['points'])*8)) if p['smooth'] else [Vector(a) for a in p['points']]
            if p['closed'] and p['smooth']:q=q[:-1]
            e=p['end'];tube([tuple(a) for a in q],p['radius'],m,closed=p['closed'],taper=(lambda u:1+(e/p['radius']-1)*u) if e else None)
        elif s=='plate':extrude(line_(),p['thick'],0,0,0,m,edge=min(p['edge'],p['thick']/2.01))
        elif s=='trim':ringline(line_(),p['radius'],m,0,0,0)
        elif s=='pad':pad(*p['size'],tuple(p['corner']) if isinstance(p['corner'],list) else p['corner'],0,0,0,m,crown=p['crown'],round=p['round'],grooves=p['channels'],buttons=p['buttons'],button=g('button'),folds=p['folds'],ring=p['ring'],piping=g('piping'),stitch=(g('stitch'),.045) if p['stitch'] else None,pinch=p['pinch'],sag=p['sag'],bend=p['bend'] if abs(p['bend'])>.01 else 0)
        elif s=='leg':leg(0,0,p['height'],m,p['top'],p['bottom'],foot=g('foot'),splay=rad(p['splay']),ang=rad(p['towards']))
        elif s=='back':
            a=p['arms'];hi=p['top'];ease=lambda u:u*u*(3-2*u);shell(plan(*p['size'],p['square']),rad(p['from']),rad(p['to']),p['bottom'],lambda u,_:hi if a is None else hi+(a-hi)*ease(min(1,max(0,(u-.35)/.45))),p['thick'],m,lean=p['lean'],flutes=p['flutes'],flute=p['flute'],belly=p['belly'],rim=g('rim'))
        elif s=='rim':P.rim(*p['size'],p['corner'],p['profile'],m,close=p['closed'])
        elif s=='leaf':
            V=[];F=[];C=[];P.oval(V,F,C,Vector((0,0,0)),rad(p['towards']),rad(p['rise']),p['length'],p['width'],p['dark'],p['light'],rib=g('rib'),droop=p['droop']);coloured(V,F,C,mat('plain_leaf',rough=.42,attr=True,coat=.35))
        elif s=='foliage':
            V=[];F=[];C=[];q=random.Random(p['seed']);a,b=p['dark'],p['light'];mix='#'+''.join(f'{(int(a[i:i+2],16)+int(b[i:i+2],16))//2:02x}' for i in(1,3,5));P.cloud(V,F,C,0,0,0,p['radius'],p['height'],[(a,mix),(mix,b),(b,b)],m,q,L=(p['leaf']*.75,p['leaf']*1.25),dens=min(1500,3000/max(.05,p['radius']**2/.2)));coloured(V,F,C,mat('plain_leaf',rough=.42,attr=True,coat=.35))
        elif s=='flower':
            V=[];F=[];C=[]
            if p['kind']=='full':P.peony(V,F,C,Matrix(),p['radius'],[(p['inside'],p['outside'])],seed=p['seed'])
            else:P.blossom(V,F,C,Matrix(),p['radius'],p['inside'],p['outside'])
            coloured(V,F,C,P.PET)
            if p['height']:P.group(n,T(0,0,p['height']));tube([(0,0,0),(.02*p['height'],0,p['height']*.5),(0,0,p['height']+.01)],.014,mat('plain_stem','#2f7d3a',.5))
        elif s=='bricks':
            h=(p['top']-p['bottom'])/p['rows'];P.bricks(outline(*p['size'],p['corner']),[(p['bottom']+i*h,p['bottom']+(i+1)*h) for i in range(p['rows'])],p['length'],p['out'],[m],random.Random(p['seed']),gap=p['gap'])
        P.group(n,T(x,y,z,*t))
    def put(l,state,M,W):
        for p in l:
            if state not in p.get('states',(state,)):continue
            n=P.count()
            if 'parts' in p:
                mv=p.get('move');B=T(*mv['at'],*[rad(a) for a in mv['turn']])@Matrix.Scale(mv['scale'],4) if mv else Matrix();r=p.get('repeat',{'times':1,'step':[0,0,0],'spin':0})
                S=[Matrix()]+([Matrix.Scale(-1,4,(1,0,0))] if 'x' in p.get('mirror','') else []);S+=[Matrix.Scale(-1,4,(0,1,0))@a for a in S] if 'y' in p.get('mirror','') else []
                for a in S:
                    for i in range(r['times']):
                        G=a@Matrix.Rotation(rad(r['spin']*i),4,'Z')@T(*[c*i for c in r['step']])@B;k=P.count();put(p['parts'],state,M,W@G);P.group(k,G)
            else:shape(p,M,W)
            new=Item.cur.objs[n:]
            if p.get('guest')=='front':Item.cur.front|=set(new)
            if p.get('guest')=='behind':Item.cur.never|=set(new)
    def make(state):put(d['parts'],state,stuffs(),Matrix())
    return make
def load(folder):
    """For design.py, which says only: import os,plain;make=plain.load(os.path.dirname(os.path.abspath(__file__)))"""
    bad,d=check(json.load(open(os.path.join(folder,'design.json'),encoding='utf8')),4)
    if bad:raise SystemExit('design.json: '+'; '.join(bad))
    return make_from(d)
if __name__=='__main__':print(guide())
