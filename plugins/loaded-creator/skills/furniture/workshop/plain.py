"""A piece of furniture written as plain data instead of Python: design.json beside piece.json, with a design.py of one line (see load).
Everything is checked before a single shape is made: known shapes, known fields, numbers inside their limits. Nothing in it can run.

{"materials":{"cloth":{"color":"#d4643f","rough":0.55,"bump":0.16,"scale":70,"sheen":0.2}},
 "parts":[{"shape":"pad","size":[0.9,0.76,0.23],"corner":0.12,"at":[0,0,0.435],"m":"cloth"},
          {"mirror":"x","parts":[{"shape":"leg","height":0.2,"at":[0.4,-0.3,0],"m":"wood"}]}]}
"""
import json,math,os,re
class Wrong(Exception):pass
MOST=420          # shapes in one state, after everything is repeated
MOST_ROOM=1500    # shapes in the walls and floor of a room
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
def letters(v,w):
    if not isinstance(v,str) or not re.fullmatch(r"[A-Za-z0-9 &'!?.,:+-]{1,22}",v):raise Wrong(f'{w} must be 1 to 22 plain letters and numbers')
    return v
letters.says='1 to 22 letters'
def pick(*a):
    def f(v,w):
        if v not in a:raise Wrong(f'{w} must be one of: '+', '.join(a))
        return v
    f.says=' | '.join(a);return f
# shape: (what it is, {field:(check, start value; ... = has to be given)})
def words(place,size,size0):
    def corner(v,w):return lot(size0,4,4)(v,w) if isinstance(v,list) else size0(v,w)
    corner.says='number, or four: back right, back left, front left, front right'
    thin=num(.002,1)
    xyz=lot(place,3,3,'[x,y,z]');xy=lot(place,2,2,'[x,y]')
    line=lot(xyz,2,80,'points [x,y,z]');flat=lot(xy,3,160,'points [x,y], going round to the left')
    wdh=lot(size,3,3,'[width,depth,height]');wd=lot(size,2,2,'[width,depth]')
    return {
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
    },xyz
SHAPES,xyz=words(num(-4,5),num(.004,6),num(0,6))
ROOM,far=words(num(-30,72),num(.004,72),num(0,72))
del ROOM['light']
ROOM['floor']=('The whole floor of the room by itself, on every tile and step of rows, with a dark bed and sides. Give it once, or once for each area. No at and no turn.',{'pattern':(pick('slabs','planks','checker','tiles'),'slabs'),'m2':(stuff,None),'joint':(stuff,...),'split':(whole(1,5),1),'gap':(num(.004,.12),.02),'round':(num(0,.06),.012),'area':(lot(num(0,64),4,4,'[x, y, width, depth] in tiles'),None),'level':(whole(0,9),None)})
ROOM.update({
 'hedge':('A wall or bank of thousands of leaves. It stands on at.',{'size':(lot(num(.05,40),3,3,'[width,depth,height]'),...),'dark':(tint,'#0f4a2b'),'light':(tint,'#7cc45f'),'leaf':(num(.04,.4),.09),'seed':(whole(0,999),1)}),
 'vines':('Leaves along an edge that hang down. at is its middle.',{'length':(num(.3,40),...),'hang':(num(.1,4),1),'dark':(tint,'#0f4a2b'),'light':(tint,'#7cc45f'),'leaf':(num(.03,.2),.062),'seed':(whole(0,999),1)}),
 'palm':('A palm tree. It stands on at.',{'height':(num(.6,12),...),'spread':(num(.4,4),1.6),'dark':(tint,'#1c7a4a'),'light':(tint,'#7ed07a'),'lean':(num(-1,1),.12),'seed':(whole(0,999),1)}),
 'fir':('A fir tree, for woods and mountains. It stands on at.',{'height':(num(.3,12),...),'dark':(tint,'#143448'),'light':(tint,'#4c9ca0'),'snow':(yes,False),'seed':(whole(0,999),1)}),
 'forest':('Many firs on ground that falls away towards the back, paler with distance. at is the middle of its front edge; it reaches away from there. For scenery behind windows.',{'size':(lot(num(.5,60),2,2,'[width,how far back]'),...),'count':(whole(1,90),30),'height':(lot(num(.3,9),2,2,'[lowest,tallest]'),[2,3.2]),'fall':(num(-1,1.5),.82),'dark':(tint,'#12303f'),'light':(tint,'#3f8a86'),'haze':(tint,'#5c78ad'),'snow':(yes,False),'seed':(whole(0,999),1)}),
 'masonry':('A wall of laid stones of different widths, facing front, with its mortar behind. at is the middle of its foot; its back is at its y.',{'size':(lot(num(.1,40),3,3,'[width,depth,height]'),...),'course':(num(.12,2),.34),'gap':(num(.01,.12),.035),'mortar':(stuff,...),'seed':(whole(0,999),1)}),
 'rock':('A cut rock with flat faces: cliffs, mountains, ice. It stands on at. cap colours its upper faces, for snow or moss.',{'size':(lot(num(.05,40),3,3,'[width,depth,height]'),...),'color':(tint,'#5d6478'),'cap':(tint,None),'peak':(num(0,1),.4),'seed':(whole(0,999),1)}),
 'crystal':('A six sided crystal with a point. It stands on at.',{'radius':(num(.02,3),...),'height':(num(.05,10),...)}),
 'sign':('Raised letters, facing front. at is the middle of their foot.',{'text':(letters,...),'height':(num(.08,3),...),'thick':(num(.005,.5),.05),'wide':(num(.8,1.6),1)}),
})
LIGHTS={
 'sun':('sun or moonlight in straight lines: it falls through windows and draws their bars on the floor. Scenery with outside true and views let it through',{'towards':(far,[8,5,-7.5]),'power':(num(.2,12),4),'color':(tint,'#ffe0b0'),'soft':(num(.2,12),2)}),
 'studio':('the hotel\'s usual room light: calm, warm from the left, cool from the right',{'strength':(num(.1,2),1),'warm':(tint,'#ffe9cf'),'cool':(tint,'#cdd9ff')}),
 'sky':('the even light from everywhere, instead of studio',{'color':(tint,...),'strength':(num(0,1.5),...)}),
 'lamp':('a small light for a wall lamp, a niche, a shelf',{'at':(far,...),'power':(num(1,400),40),'color':(tint,'#ffc98a'),'radius':(num(.02,1),.15)}),
 'area':('a soft light from one point towards another: a window, the moon',{'at':(far,...),'to':(far,...),'size':(lot(num(.1,30),2,2,'[width,height]'),[2,2]),'power':(num(1,4000),200),'color':(tint,'#fff1dc')})}
COMMON={'m':'material','at':'[x,y,z]','turn':'degrees about x, y, z','states':'only in these states, such as [1]','guest':'front or behind: always before or behind a seated guest'}
GROUPS={'mirror':'x, y or xy: the parts and their mirror images','repeat':'{"times":5,"step":[0.2,0,0],"spin":0}: each copy moves on by step and turns about the middle by spin degrees','move':'{"at":[x,y,z],"turn":[rx,ry,rz],"scale":1}','parts':'the parts inside'}
GROUPS_ROOM={'wall':'left or right, outermost only: the parts hang on that back wall. Then x runs along the wall from left to right as people see it, starting at its left end, y 0 is the face of the wall, larger y comes into the room, z is up','outside':'true: scenery behind a window. It never blocks the sun and is cut off where the walls end'}
FINISH={'color':tint,'rough':num(0,1),'metal':num(0,1),'bump':num(0,1),'scale':num(1,300),'vary':num(0,.6),'sheen':num(0,1),'coat':num(0,1),'emit':num(0,6),'see_through':num(0,.98),'kind':pick('marble','veins','wood','stone'),'color2':tint}
def guide(SHAPES=SHAPES):
    show=lambda f:getattr(f,'says','number or [x,y,z] radii')
    return '\n'.join(f'- {n}: {t} '+'; '.join(f'{k} ({show(c)}'+('' if d is ... else f', {json.dumps(d)}' if d not in(None,[]) else ', optional')+')' for k,(c,d) in fields.items()) for n,(t,fields) in SHAPES.items())+'\nEvery shape also takes: '+'; '.join(f'{k}: {v}' for k,v in COMMON.items())+'.\nInstead of a shape, a part can be a group: '+'; '.join(f'{k}: {v}' for k,v in (GROUPS|(GROUPS_ROOM if SHAPES is ROOM else {})).items())+'.\nMaterials: '+'; '.join(f'{k} ({show(c)})' for k,c in FINISH.items())+'.'
def check(d,states=1,rows=None):
    """Everything that is wrong, or nothing. Returns the clean design as the second value. With rows it is the walls and floor of a room."""
    room=rows is not None;SHAPES_,xyz_,MOST_=(ROOM,far,MOST_ROOM) if room else (SHAPES,xyz,MOST);tiles=sum(c!='x' for l in rows or [] for c in l)
    bad=[];out={'materials':{},'parts':[]}
    def note(f,*a):
        try:return f(*a)
        except Wrong as e:
            if len(bad)<12:bad.append(str(e))
    if not isinstance(d,dict):return ['the design must be an object with materials and parts'],out
    for k in d:
        if k not in('materials','parts',*(('lights','height','below') if room else ())):bad.append(f'unknown field {str(k)[:30]}: a design has materials and parts'+(', lights, height and below' if room else ''))
    ms=d.get('materials')
    if not isinstance(ms,dict) or not 1<=len(ms)<=(40 if room else 24):bad.append(f'materials must hold 1 to {40 if room else 24} of them');ms={}
    for n,m in ms.items():
        if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,23}',str(n)) or not isinstance(m,dict):bad.append(f'material {str(n)[:30]}: letters, numbers and dashes for its name, an object for its look');continue
        q=out['materials'][n]={}
        if room and 'view' in m:
            for k in m:
                if k not in('view','glow'):bad.append(f'material {n}: a view has only view and glow')
            q['view']=note(lot(tint,2,8,'colours'),m['view'],f'material {n}: view');q['glow']=note(num(.05,3),m.get('glow',1),f'material {n}: glow');continue
        for k,v in m.items():
            if k not in FINISH:bad.append(f'material {n}: unknown field {str(k)[:30]}. Known: '+', '.join(FINISH));continue
            q[k]=note(FINISH[k],v,f'material {n}: {k}')
        if 'color' not in m:bad.append(f'material {n}: color is missing')
        if m.get('kind') in('marble','veins') and 'color2' not in m:bad.append(f'material {n}: {m["kind"]} needs color2 for its veins')
    def known(v,w):
        if v not in out['materials']:raise Wrong(f'{w}: there is no material {str(v)[:30]}')
        return v
    def parts(l,w,deep,times):
        if not isinstance(l,list) or not 1<=len(l)<=(600 if room else 300):raise Wrong(f'{w} must be a list of 1 to {600 if room else 300} parts')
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
                if k not in(*GROUPS,*(("wall","outside") if room else ()),'states','guest'):raise Wrong(f'{w}: a group has no {str(k)[:30]}')
            q={};k=1;common(p,w,q)
            if 'outside' in p:q['outside']=yes(p['outside'],w+'.outside')
            if 'wall' in p:
                if deep:raise Wrong(f'{w}: wall belongs to the outermost group')
                q['wall']=pick('left','right')(p['wall'],w+'.wall')
            if 'mirror' in p:q['mirror']=pick('x','y','xy')(p['mirror'],w+'.mirror');k*=4 if q['mirror']=='xy' else 2
            if 'repeat' in p:
                r=p['repeat']
                if not isinstance(r,dict) or set(r)-{'times','step','spin'}:raise Wrong(f'{w}.repeat takes times, step and spin')
                q['repeat']={'times':whole(1,60)(r.get('times'),w+'.repeat.times'),'step':xyz_(r.get('step',[0,0,0]),w+'.repeat.step'),'spin':num(-360,360)(r.get('spin',0),w+'.repeat.spin')};k*=q['repeat']['times']
            if 'move' in p:
                r=p['move']
                if not isinstance(r,dict) or set(r)-{'at','turn','scale'}:raise Wrong(f'{w}.move takes at, turn and scale')
                q['move']={'at':xyz_(r.get('at',[0,0,0]),w+'.move.at'),'turn':lot(num(-360,360),3,3)(r.get('turn',[0,0,0]),w+'.move.turn'),'scale':num(.05,5)(r.get('scale',1),w+'.move.scale')}
            if times*k>MOST_:raise Wrong(f'{w}: too many copies')
            q['parts'],n=parts(p['parts'],w+'.parts',deep+1,times*k);return q,n*k
        s=p.get('shape')
        if s not in SHAPES_:raise Wrong(f'{w}: unknown shape {str(s)[:30]}. Known: '+', '.join(SHAPES_))
        f=SHAPES_[s][1];q={'shape':s,'at':xyz_(p.get('at',[0,0,0]),w+'.at'),'turn':lot(num(-360,360),3,3)(p.get('turn',[0,0,0]),w+'.turn')};common(p,w,q)
        for k in p:
            if k not in f and k not in('shape',*COMMON):raise Wrong(f'{w}: {s} has no {str(k)[:30]}. It has: '+', '.join(f))
        for k,(c,start) in f.items():
            if k in p:q[k]=c(p[k],f'{w}.{k}')
            elif start is ...:raise Wrong(f'{w}: {s} needs {k}')
            else:q[k]=start
            if c is stuff and q[k] is not None:known(q[k],f'{w}.{k}')
        if s in('plate','trim') and (q['outline'] is None)==(q['size'] is None):raise Wrong(f'{w}: {s} needs either outline or size')
        if s=='floor':
            if deep:raise Wrong(f'{w}: floor stands outside every group')
            n=q['split'];most=tiles*(n if q['pattern']=='planks' else n*n)
            if q['area']:most=min(most,(q['area'][2]+1)*(q['area'][3]+1)*n*n)
            if most>4200:raise Wrong(f'{w}: {round(most)} pieces of floor; 4200 is the most. Use a smaller split')
            if q['pattern']=='checker' and not q['m2']:raise Wrong(f'{w}: checker needs m2')
        if s=='bricks' and q['top']<=q['bottom']:raise Wrong(f'{w}: top must be above bottom')
        if s=='back' and q['to']-q['from']<20:raise Wrong(f'{w}: to must be at least 20 degrees past from')
        if s not in('light','leaf','flower','hedge','vines','palm','fir','forest','rock'):q['m']=known(stuff(p.get('m'),f'{w}.m of this {s}'),w+'.m')
        return q,1
    got=note(parts,d.get('parts'),'parts',0,1)
    if got:
        out['parts']=got[0]
        if got[1]>MOST_:bad.append(f'{got[1]} shapes after repeating; {MOST_} is the most')
    if room:
        ls=d.get('lights',[]);out['lights']=[];out['height']=note(num(1,12),d.get('height',5.5),'height');out['below']=note(num(44,160),d.get('below',44),'below')
        if not isinstance(ls,list) or len(ls)>40:bad.append('lights must be a list of up to 40');ls=[]
        for i,l in enumerate(ls):
            k=l.get('kind') if isinstance(l,dict) else None
            if k not in LIGHTS:bad.append(f'lights[{i}]: kind is one of '+', '.join(LIGHTS));continue
            f=LIGHTS[k][1];q={'kind':k}
            for n in l:
                if n!='kind' and n not in f:bad.append(f'lights[{i}]: {k} has no {str(n)[:30]}. It has: '+', '.join(f))
            for n,(c,start) in f.items():
                if n not in l and start is ...:bad.append(f'lights[{i}]: {k} needs {n}');continue
                q[n]=note(c,l[n],f'lights[{i}].{n}') if n in l else start
            out['lights'].append(q)
        bad=bad[:14]
    return bad,out
def make_from(d,rows=None):
    """The design as a make(state) for the studio. With rows: as a make() for room.py, where y counts towards the viewer."""
    from kit import mat,box,slab,disc,ball,lathe,tube,extrude,outline,ringline,leg,pad,plan,shell,glow,coloured,lin,T,Item,Vector,Matrix,np
    import parts as P,random,kit
    rad=math.radians;Y=-1 if rows else 1
    def stuffs():return {n:kit.view(n,m['view'],m['glow']) if 'view' in m else mat(n,**{{'see_through':'trans'}.get(k,k):v for k,v in m.items()}) for n,m in d['materials'].items()}
    def shape(p,M,W):
        s=p['shape'];g=lambda k:M.get(p.get(k)) if p.get(k) else None;m=g('m');n=P.count();x,y,z=p['at'];t=[rad(a) for a in p['turn']]
        def line_(k='outline'):
            if p[k] is None:return outline(*p['size'],tuple(p['corner']) if isinstance(p['corner'],list) else p['corner'])
            return [(q.x,q.y) for q in P.curve([(*a,0) for a in p[k]+p[k][:1]],min(240,len(p[k])*6))[:-1]] if p['smooth'] else [tuple(a) for a in p[k]]
        y*=Y
        if s=='floor':return floor(p,m,g('m2'),g('joint'))
        if s=='light':
            q=W@Vector((x,y,z));glow(q.x,q.y,q.z,p['radius'],p['color'],p['strength']);return
        if s=='box':box(*p['size'],0,0,0,m,r=p['round'])
        elif s=='slab':slab(*p['size'],p['corner'],0,0,0,m,edge=min(p['edge'],p['size'][2]/2.01))
        elif s=='disc':disc(p['radius'],p['height'],0,0,0,m,b=min(p['edge'],p['radius']/2))
        elif s=='ball':P.egg(*(p['radius'] if isinstance(p['radius'],list) else [p['radius']]*3),0,0,0,m)
        elif s=='lathe':lathe([(max(1e-4,r),h) for r,h in p['profile']],0,0,0,m,cap=p['closed'],flute=p['flutes'],depth=p['depth'])
        elif s=='tube':
            pts=[[a,b*Y,c] for a,b,c in p['points']];q=P.curve(pts+(pts[:1] if p['closed'] else []),min(160,len(pts)*8)) if p['smooth'] else [Vector(a) for a in pts]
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
        elif s in('hedge','vines','palm','fir','forest','masonry','rock','crystal','sign'):nature(p,m,M)
        elif s=='flower':
            V=[];F=[];C=[]
            if p['kind']=='full':P.peony(V,F,C,Matrix(),p['radius'],[(p['inside'],p['outside'])],seed=p['seed'])
            else:P.blossom(V,F,C,Matrix(),p['radius'],p['inside'],p['outside'])
            coloured(V,F,C,P.PET)
            if p['height']:P.group(n,T(0,0,p['height']));tube([(0,0,0),(.02*p['height'],0,p['height']*.5),(0,0,p['height']+.01)],.014,mat('plain_stem','#2f7d3a',.5))
        elif s=='bricks':
            h=(p['top']-p['bottom'])/p['rows'];P.bricks(outline(*p['size'],p['corner']),[(p['bottom']+i*h,p['bottom']+(i+1)*h) for i in range(p['rows'])],p['length'],p['out'],[m],random.Random(p['seed']),gap=p['gap'])
        P.group(n,T(x,y,z,*t))
    def nature(p,m,M):
        s=p['shape'];q=random.Random(p.get('seed',1));LF=mat('plain_leaf',rough=.42,attr=True,coat=.35)
        mix=lambda a,b,u:'#'+''.join(f'{round(int(a[i:i+2],16)*(1-u)+int(b[i:i+2],16)*u):02x}' for i in(1,3,5))
        if s in('hedge','vines'):
            pal=[mix(p['dark'],p['light'],u) for u in(0,.25,.5,.75,1)];P_=[];N=[];e=p['leaf']
            if s=='hedge':
                w,d_,h=p['size'];n=int(min(22000,max(60,(w*h+w*d_+2*d_*h)*1.5/(e*e))))
                box(w*.96,d_*.7,h*.94,0,0,0,mat('plain_moss'+p['dark'],mix('#000000',p['dark'],.55),.95),0)
                for _ in range(n):
                    x=q.uniform(-w/2,w/2);k=q.random();wave=.09*math.sin(x*1.9+q.random())*min(1,d_)
                    if k<w*h/(w*h+w*d_+d_*h):P_.append((x,-d_/2-abs(q.gauss(0,.4*e))+wave*.5,q.uniform(0,h)));N.append((.1,-1,.35))
                    elif k<(w*h+w*d_)/(w*h+w*d_+d_*h):P_.append((x,q.uniform(-d_/2,d_/2),h+q.gauss(0,.4*e)+wave));N.append((0,-.4,1))
                    else:P_.append((q.choice((-1,1))*w/2,q.uniform(-d_/2,d_/2),q.uniform(0,h)));N.append((.6 if q.random()<.5 else -.6,-.5,.4))
            else:
                L=p['length']
                for _ in range(int(min(9000,L*520))):P_.append((q.uniform(-L/2,L/2),-q.gauss(.03,.05),abs(q.gauss(0,.08))));N.append((0,-.8,.8))
                for i in range(int(L*7)):
                    x=q.uniform(-L/2,L/2);h=(.25+.75*q.random()**1.6)*p['hang'];n=int(h*24)
                    for k in range(n):P_.append((x+.05*math.sin(k*.7+i),-.08-q.random()*.05,-k/24));N.append((0,-1,.1))
            coloured(*kit.leaves(P_,N,e,pal),LF)
        elif s=='palm':
            H,R_,le=p['height'],p['spread'],p['lean'];limb=[(le*H*.3*t*t,0,H*t) for t in kit.np.linspace(0,1,14)];tube(limb,.05+.018*H,mat('plain_trunk','#8a6440',.9,bump=.8,scale=25),taper=lambda t:1.25-.5*t);x0=limb[-1][0];V=[];F=[];C=[]
            for i in range(13):
                a=2*math.pi*i/13+q.random()*.3;L=R_*q.uniform(.9,1.12);dr=Vector((math.cos(a),math.sin(a),0));c=Vector((x0,0,H));an=.75-.25*(i%2)
                for k in range(15):
                    t=k/14
                    for sd in(-1,1):kit.blade(V,F,C,tuple(c),a+sd*(1.25-.75*t),.34*R_*math.sin(math.pi*(t*.8+.16)),.058*R_,an-.25,.7,lin(p['dark']),lin(p['light']),n=3)
                    c=c+(dr*math.cos(an)+Vector((0,0,1))*math.sin(an))*L/14;an-=.125
            coloured(V,F,C,LF)
        elif s=='forest':
            w,d_=p['size'];lo,hi=p['height'];n=p['count']
            for i in range(n):
                u=(i+q.random())/n;y=u*d_;k=P.count();nature({'shape':'fir','seed':p['seed']*91+i,'height':q.uniform(lo,hi)*(1.12-.22*u),'dark':mix(p['dark'],p['haze'],u*.7),'light':mix(p['light'],p['haze'],u*.55),'snow':p['snow'] and i%3!=0},m,M)
                P.group(k,T((q.random()-.5)*w,y,-p['fall']*y+q.uniform(-.12,.12)))
        elif s=='masonry':
            w,d_,h=p['size'];n=max(1,round(h/p['course']));c=h/n;g=p['gap'];box(w-g-.06,d_*.8,h-g-.03,0,-d_*.4,0,M[p['mortar']],0)
            for j in range(n):
                x=-w/2
                while x<w/2-1e-6:
                    e=min(c*q.uniform(1,1.85),w/2-x);e=w/2-x if w/2-x-e<c*.7 else e;t=d_*q.uniform(.86,1);box(e-g,t,c-g,x+e/2,-t/2,j*c,m,min(.05,c*.16));x+=e
        elif s=='fir':
            H=p['height'];V=[];F=[];C=[];K=7;c4=lambda h:(*lin(h)[:3],1);A,B=p['dark'],p['light'];lathe([(.035*H,-.05*H),(.026*H,.2*H)],0,0,0,mat('plain_firwood','#4c3040',.8))
            for k in range(K):
                u=k/(K-1);z=.14*H+.74*H*u;R_=.23*H*(1-u)**.85+.05*H;n=22;o=len(V);V.append((0,0,z+.3*H*(1-.45*u)));C.append(c4('#eaf4ff' if p['snow'] else mix(A,B,.4)))
                for i in range(n):a=i*2*math.pi/n+k*.31;g=(1 if i%2 else .74)*q.uniform(.9,1.08);V.append((R_*g*math.cos(a),R_*g*math.sin(a),z-(.045*H if i%2 else -.01*H)*q.uniform(.8,1.2)));C.append(c4(mix(B,'#eaf4ff',.35) if p['snow'] and i%2 else B if i%2 else A))
                for i in range(n):a=i*2*math.pi/n+k*.31;V.append((R_*.55*math.cos(a),R_*.55*math.sin(a),z+.11*H*(1-.4*u)));C.append(c4(mix('#000000',A,.75)))
                F+=[(o,o+1+n+i,o+1+n+(i+1)%n) for i in range(n)]+[(o+1+n+i,o+1+i,o+1+(i+1)%n,o+1+n+(i+1)%n) for i in range(n)]
            coloured(V,F,C,mat('plain_fir',rough=.75,attr=True,coat=.1),smooth=False)
        elif s=='rock':
            w,d_,h=p['size'];nu=max(7,min(40,int(w/max(.12,h*.22))+6));nv=6;V=[];F=[];C=[];pk=p['peak'];G=[[None]*nu for _ in range(nv+1)]
            top=[1-pk*q.random() if 0<i<nu-1 else 1-pk for i in range(nu)]
            for j in range(nv+1):
                v=j/nv
                for i in range(nu):
                    a=2*math.pi*(i+.5*(j%2))/nu;k=(1-.62*v**1.5)*q.uniform(.84,1.08) if v<1 else .0
                    G[j][i]=(w/2*math.cos(a)*max(k,.10),d_/2*math.sin(a)*max(k,.10),h*v*(top[i]*.5+.5 if 0<j<nv else 1)-(0 if j else .02))
            for j in range(nv):
                for i in range(nu):
                    a,b,c,e=G[j][i],G[j][(i+1)%nu],G[j+1][(i+1)%nu],G[j+1][i]
                    for t in((a,b,c),(a,c,e)):
                        P_=[Vector(x) for x in t];nn=(P_[1]-P_[0]).cross(P_[2]-P_[0]);up=nn.normalized().z if nn.length>1e-9 else 1;z=sum(x.z for x in P_)/3/h
                        col=p['cap'] if p['cap'] and (up>.42 and z>.3 or z>.78 and q.random()<.8) else mix(p['color'],'#ffffff' if q.random()<.5 else '#000000',q.uniform(0,.16));o=len(V);V+=[tuple(x) for x in P_];F.append((o,o+1,o+2));C+=[(*lin(col)[:3],1)]*3
            coloured(V,F,C,mat('plain_rock',rough=.7,attr=True),smooth=False)
        elif s=='crystal':
            R_,H=p['radius'],p['height'];o=lathe([(R_*.8,0),(R_,H*.22),(R_*.86,H*.74),(1e-4,H)],0,0,0,m,seg=6);[setattr(f,'use_smooth',False) for f in Item.cur.objs[-1].data.polygons]
        else:
            t=kit.bpy.data.curves.new('sign','FONT');t.body=p['text'];t.align_x='CENTER';t.size=p['height']*1.38;t.extrude=p['thick']/2;t.bevel_depth=min(.012,p['thick']/5);t.bevel_resolution=2;t.space_character=1.04;f=sign_font()
            if f:t.font=f
            o=kit.bpy.data.objects.new('sign',t);o.matrix_world=T(0,-p['thick']/2,0,math.pi/2)@Matrix.Diagonal((p['wide'],1,1,1));kit.add(o,m,smooth=False)
    def sign_font():
        import glob
        for f in glob.glob(os.path.join(kit.bpy.utils.system_resource('DATAFILES'),'fonts','Inter*')):
            try:return kit.bpy.data.fonts.load(f,check_existing=True)
            except RuntimeError:pass
    def put(l,state,M,W):
        for p in l:
            if state not in p.get('states',(state,)):continue
            n=P.count()
            if 'parts' in p:
                mv=p.get('move');B=T(mv['at'][0],mv['at'][1]*Y,mv['at'][2],*[rad(a) for a in mv['turn']])@Matrix.Scale(mv['scale'],4) if mv else Matrix();r=p.get('repeat',{'times':1,'step':[0,0,0],'spin':0})
                hung=(T(-.5,.5,0) if p['wall']=='right' else T(-.5,.5-len(rows),0,0,0,math.pi/2)) if p.get('wall') else Matrix()
                S=[Matrix()]+([Matrix.Scale(-1,4,(1,0,0))] if 'x' in p.get('mirror','') else []);S+=[Matrix.Scale(-1,4,(0,1,0))@a for a in S] if 'y' in p.get('mirror','') else []
                for a in S:
                    for i in range(r['times']):
                        G=hung@B@a@Matrix.Rotation(rad(r['spin']*i),4,'Z')@T(r['step'][0]*i,r['step'][1]*i*Y,r['step'][2]*i) if rows else a@Matrix.Rotation(rad(r['spin']*i),4,'Z')@T(r['step'][0]*i,r['step'][1]*i*Y,r['step'][2]*i)@B;k=P.count();put(p['parts'],state,M,W@G);P.group(k,G)
            else:shape(p,M,W)
            new=Item.cur.objs[n:]
            if p.get('outside'):
                Item.cur.outside=True
                for o in new:o.visible_shadow=False;o.visible_diffuse=False
            if p.get('guest')=='front':Item.cur.front|=set(new)
            if p.get('guest')=='behind':Item.cur.never|=set(new)
    def floor(p,m,m2,joint):
        ax=p['area'] or [0,0,len(rows[0]),len(rows)];n=p['split'];gap=p['gap']/2
        inside=lambda x,y:ax[0]-1e-6<=x<=ax[0]+ax[2]+1e-6 and ax[1]-1e-6<=y<=ax[1]+ax[3]+1e-6
        there=lambda x,y:0<=y<len(rows) and 0<=x<len(rows[0]) and rows[y][x]!='x' and (p['level'] is None or int(rows[y][x])==p['level']) and inside(x+.5,y+.5)
        high=lambda x,y:int(rows[y][x])*kit.LEVEL
        def lay(x0,x1,y0,y1,z,q):kit.bx(x0-.5+gap,x1-.5-gap,y0-.5+gap,y1-.5-gap,z-.05,z,q,p['round'],seg=2)
        for y in range(len(rows)):
            for x in range(len(rows[0])):
                if not there(x,y):continue
                z=high(x,y);kit.bx(x-.5,x+.5,y-.5,y+.5,z-.42-(z if z else 0),z-.02,joint,0)
                if p['pattern']=='planks':continue
                for j in range(n):
                    for i in range(n):lay(x+i/n,x+(i+1)/n,y+j/n,y+(j+1)/n,z,m2 if m2 and (p['pattern']=='checker' and (x*n+i+y*n+j)%2 or p['pattern']!='checker' and (x*n+i)*7%5==(y*n+j)*3%5) else m)
        if p['pattern']=='planks':
            for y in range(len(rows)):
                x=0
                while x<len(rows[0]):
                    if not there(x,y):x+=1;continue
                    e=x
                    while e<len(rows[0]) and there(e,y) and rows[y][e]==rows[y][x]:e+=1
                    for j in range(n):
                        a=x;cut=x+.7+((y*n+j)*1.37)%2.4
                        while a<e-1e-6:
                            b=min(e,cut) if e-cut>.35 else e
                            lay(a,b,y+j/n,y+(j+1)/n,high(x,y),m2 if m2 and int(a*3+y*n+j)%4==0 else m);a=b;cut+=2.4
                    x=e
    def make(state=0):
        M=stuffs();put(d['parts'],state,M,Matrix());views={M[n].name for n,m in d['materials'].items() if 'view' in m}
        for o in Item.cur.objs:
            if views and o.type=='MESH' and any(q and q.name in views for q in o.data.materials):o.visible_shadow=False
        for l in d.get('lights',[]):
            k=l['kind']
            if k=='studio':kit.studio(l['warm'],l['cool'],l['strength'])
            elif k=='sun':
                q=kit.bpy.data.lights.new('sun','SUN');q.energy=l['power'];q.color=lin(l['color'])[:3];q.angle=rad(l['soft']);o=kit.bpy.data.objects.new('sun',q);a,b,c=l['towards'];o.rotation_euler=Vector((a,-b,c)).to_track_quat('-Z','Y').to_euler();kit.bpy.context.scene.collection.objects.link(o)
            elif k=='sky':kit.sky(l['color'],l['strength'])
            elif k=='lamp':kit.lamp(*l['at'],l['power'],l['color'],l['radius'])
            else:kit.area(l['at'],l['to'],*l['size'],l['power'],l['color'])
    return make
def load(folder):
    """For design.py, which says only: import os,plain;make=plain.load(os.path.dirname(os.path.abspath(__file__)))"""
    bad,d=check(json.load(open(os.path.join(folder,'design.json'),encoding='utf8')),4)
    if bad:raise SystemExit('design.json: '+'; '.join(bad))
    return make_from(d)
def load_room(folder):
    """For room/design.py, which says only: import os,plain;make,HEIGHT,BELOW=plain.load_room(os.path.dirname(os.path.abspath(__file__)))"""
    rows=json.load(open(os.path.join(folder,'..','world.json'),encoding='utf8'))['rows'];bad,d=check(json.load(open(os.path.join(folder,'design.json'),encoding='utf8')),1,rows)
    if bad:raise SystemExit('design.json: '+'; '.join(bad))
    return make_from(d,rows),d['height'],d['below']
if __name__=='__main__':print(guide())
