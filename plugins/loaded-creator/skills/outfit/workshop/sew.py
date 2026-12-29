"""Clothes and characters as plain data: outfits/<name>/design.json, cut with the tools of tailor.py. Nothing in a design is ever run:
its formulas are read letter by letter here and know numbers, a few words and a few functions.

outfits/<name>/design.py is then only:  import os,sew;make=sew.load(os.path.dirname(os.path.abspath(__file__)))
"""
import ast,json,math,os,re
class Wrong(Exception):pass
ZONES=('pelvis','belly','chest','neck','head','shoulder','upperarm','forearm','hand','thigh','shin','foot')
JOINTS=('Hips','Spine','Spine1','Spine2','Neck','Head','Tail1','Tail2','Tail3','Tail4','Tail5')+tuple(s+n for s in('Left','Right') for n in('Shoulder','Arm','ForeArm','Hand','UpLeg','Leg','Foot','ToeBase'))
BODIES={'top':('lion','lioness','cub'),'bottoms':('lion','lioness','cub'),'shoes':('lion','lioness','cub'),'hat':('lion','lioness','cub'),'accessory':('lion','lioness','cub'),'body':('lion',)}
FN={'abs':(abs,1),'min':(min,0),'max':(max,0),'sin':(lambda v:math.sin(v) if abs(v)<1e6 else 0,1),'cos':(lambda v:math.cos(v) if abs(v)<1e6 else 0,1),'sqrt':(lambda v:math.sqrt(max(0,v)),1)}
PARTS=('Torso','Neck','Upper arms','Forearms','Hands','Palm shorts','Legs','Ankles','Paws','Court trainers')
MOST=600;HEAVY=4000;BALLS=9000
def formula(s,names,w,lets=None):
    """A formula as a function of a dict of names. Only what is listed here exists."""
    lets=lets or {};cost=[0]
    if isinstance(s,bool):f=lambda e:s;f.cost=1;return f
    if isinstance(s,(int,float)):
        if not math.isfinite(s) or abs(s)>1000:raise Wrong(f'{w}: {s} is too large')
        f=lambda e:s;f.cost=1;return f
    if not isinstance(s,str) or not 1<=len(s)<=600:raise Wrong(f'{w} must be a number or a formula of up to 600 letters')
    if not re.fullmatch(r"[A-Za-z0-9_ .,+\-*/()<>=!]+",s):raise Wrong(f'{w}: a formula has letters, numbers, + - * / ( ) < > = and commas only')
    try:t=ast.parse(s.strip(),mode='eval').body
    except (SyntaxError,ValueError,RecursionError,MemoryError):raise Wrong(f'{w}: this formula cannot be read: {s[:60]}')
    if sum(1 for _ in ast.walk(t))>260:raise Wrong(f'{w}: this formula is too long. Name a part of it in let')
    def go(n):
        if isinstance(n,ast.Constant) and isinstance(n.value,(int,float)) and abs(n.value)<=1000:v=n.value;return lambda e:v
        if isinstance(n,ast.Name):
            i=n.id
            if i in lets:cost[0]+=lets[i].cost;q=lets[i];return lambda e:q(e)
            if i not in names:raise Wrong(f'{w}: there is no {i[:30]} here. Known: '+', '.join([*names,*lets]))
            return lambda e:e[i]
        if isinstance(n,ast.BoolOp):
            q=[go(v) for v in n.values];both=isinstance(n.op,ast.And);return (lambda e:all(f(e) for f in q)) if both else (lambda e:any(f(e) for f in q))
        if isinstance(n,ast.UnaryOp) and isinstance(n.op,(ast.Not,ast.USub,ast.UAdd)):
            f=go(n.operand);return (lambda e:not f(e)) if isinstance(n.op,ast.Not) else (lambda e:-f(e)) if isinstance(n.op,ast.USub) else f
        if isinstance(n,ast.BinOp) and isinstance(n.op,(ast.Add,ast.Sub,ast.Mult,ast.Div)):
            a,b=go(n.left),go(n.right);o=type(n.op)
            if o is ast.Div:
                def over(e):v=b(e);return a(e)/v if abs(v)>1e-9 else 0
                return over
            return (lambda e:a(e)+b(e)) if o is ast.Add else (lambda e:a(e)-b(e)) if o is ast.Sub else (lambda e:a(e)*b(e))
        if isinstance(n,ast.IfExp):a,b,c=go(n.test),go(n.body),go(n.orelse);return lambda e:b(e) if a(e) else c(e)
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in FN and not n.keywords and 1<=len(n.args)<=6:
            f,k=FN[n.func.id];q=[go(v) for v in n.args]
            if k and len(q)!=k or not k and len(q)<2:raise Wrong(f'{w}: {n.func.id} has another number of values')
            return lambda e:f(*[v(e) for v in q])
        if isinstance(n,ast.Compare):
            left=n.left
            if isinstance(left,ast.Name) and left.id=='zone':
                if 'zone' not in names:raise Wrong(f'{w}: zone is not known here')
                r=n.comparators[0];l=[r] if isinstance(r,ast.Name) else r.elts if isinstance(r,ast.Tuple) else []
                if len(n.ops)!=1 or not isinstance(n.ops[0],(ast.In,ast.NotIn,ast.Eq,ast.NotEq)) or not l or not all(isinstance(q,ast.Name) and q.id in ZONES for q in l):raise Wrong(f'{w}: write zone in (chest, belly). The zones are '+', '.join(ZONES))
                z=frozenset(q.id for q in l);yes=isinstance(n.ops[0],(ast.In,ast.Eq));return lambda e:(e['zone'] in z)==yes
            q=[go(v) for v in [left,*n.comparators]];ok={ast.Lt:lambda a,b:a<b,ast.LtE:lambda a,b:a<=b,ast.Gt:lambda a,b:a>b,ast.GtE:lambda a,b:a>=b}
            if not all(type(o) in ok for o in n.ops):raise Wrong(f'{w}: compare with < <= > >=')
            o=[ok[type(o)] for o in n.ops]
            def all_(e):v=[f(e) for f in q];return all(c(a,b) for c,a,b in zip(o,v,v[1:]))
            return all_
        raise Wrong(f'{w}: this formula has something that is not known here')
    f=go(t);f.cost=cost[0]+sum(1 for _ in ast.walk(t))
    if f.cost>HEAVY:raise Wrong(f'{w}: this formula has too many parts, with the ones from let')
    return f
# What every step takes: name -> (kind, first value). ... means it has to be given. Kinds with a range are checked when the numbers are known.
num=lambda a,b,says=None:('num',a,b);P=('point',);M=('stuff',);B=('bone',);YES=('yes',);WHERE=('where',);ON=('made',);R=num(.0008,.5)
AT={'at':(P,None),'on':(ON,None),'front':(('pair',-1,2),None),'back':(('pair',-1,2),None),'lift':(num(-.05,.2),0)}
STEPS={
 'form':('A smooth skin round the body, out away from it. Cloth is cut from it. of names pieces made with flesh, for clothes on a figure of your own. body names parts of the hotel\'s body instead of the whole, for shoes: ["Paws","Ankles","Legs"], for the lioness ["Court trainers","Ankles"]; smooth 5 keeps their shape, 22 makes them round.',{'as':(('new',),...),'out':(num(0,.08),.014),'of':(('list',ON,1,6),None),'body':(('list',('part',),1,6),None),'fine':(num(.0065,.02),.0085),'smooth':(('whole',2,30),12)}),
 'cut':('Cloth: the part of a form where the formula is true. flare [x,y,z] moves each point by three formulas; or {"below":z,"by":0.3} widens it outwards below a height.',{'as':(('new',),...),'from':(ON,...),'where':(WHERE,...),'m':(M,...),'thick':(num(.002,.03),.008),'flare':(('flare',),None),'folds':(num(0,.012),.0045)}),
 'skirt':('A skirt or the tails of a coat, all round both legs, from top down to bottom. Cloth cut from the form below the hips splits like trousers, so this is the way for skirts and long coats. open leaves the front open (in radians), waves [number, depth] gives folds.',{'as':(('new',),...),'from':(ON,...),'top':(num(.1,1),...),'bottom':(num(.03,.9),...),'m':(M,...),'flare':(num(0,1.2),.4),'open':(num(0,3),0),'waves':(('pair',0,40),None),'thick':(num(.002,.03),.008),'out':(num(-.02,.08),.002)}),
 'hem':('A rolled edge along the open sides of a cloth.',{'on':(ON,...),'m':(M,...),'r':(num(.001,.03),.007),'where':(WHERE,None)}),
 'seam':('A line that follows the cloth through points near it: piping, stripes, panels, pocket edges.',{'on':(ON,...),'points':(('list',P,2,40),...),'m':(M,...),'r':(num(.001,.03),.0026),'out':(num(-.01,.05),.001),'closed':(YES,False)}),
 'patch':('A flap, pocket or badge that bends with the cloth.',{'on':(ON,...),'at':(P,...),'size':(('pair',.004,.6),...),'m':(M,...),'thick':(num(.001,.03),.006),'turn':(num(-7,7),0),'round':(num(0,1),.3)}),
 'ball':('A ball.',{**AT,'r':(R,...),'m':(M,...),'squash':(num(.05,6),1),'facing':(P,None),'bone':(B,None)}),
 'disc':('A button, coin or plate; r is its radius, h its thickness.',{**AT,'r':(R,...),'h':(R,...),'m':(M,...),'facing':(P,None),'bone':(B,None),'sides':(('whole',6,48),24)}),
 'box':('A block with rounded edges. With on, the third size is its thickness.',{**AT,'size':(('triple',.001,.8),...),'m':(M,...),'facing':(P,None),'bone':(B,None),'round':(num(0,.5),.25)}),
 'tube':('A round bar through points. on: the points are pulled onto that cloth and lifted.',{'points':(('list',P,2,80),...),'r':(num(.001,.12),...),'m':(M,...),'closed':(YES,False),'bone':(B,None),'on':(ON,None),'lift':(num(-.05,.2),0)}),
 'ring':('A round hoop: brims, rims, glasses, bracelets. facing is the way its hole looks. wide stretches it.',{'at':(P,...),'radius':(R,...),'r':(num(.001,.12),...),'m':(M,...),'facing':(P,[0,0,1]),'wide':(num(.3,3),1),'bone':(B,None)}),
 'turned':('A profile [radius,height] turned round at: hats, crowns, cuffs, helmets. tilt is in degrees about x, y, z. deep is how much longer it is from front to back, ribs [number, depth] knits it, ends closes top and bottom.',{'at':(P,...),'profile':(('list',('pair',-.6,.8),2,40),...),'m':(M,...),'tilt':(('triple',-180,180),(0,0,0)),'deep':(num(.5,2),1.05),'ribs':(('pair',0,90),None),'ends':(YES,False),'bone':(B,'Head')}),
 'flesh':('Shapes that melt into one skin: a body, a head, a hood, a bow. Shapes are {"ball":[x,y,z],"r":[rx,ry,rz],"turn":[radians]} and {"limb":[[x,y,z,r],...]}; what is not in the middle is made on both sides unless mirror is false. paint colours parts of it, the first true formula wins. Without bone it bends with the joints, with bone it stays hard on one.',{'as':(('new',),None),'shapes':(('shapes',),...),'m':(M,...),'paint':(('paint',),None),'bone':(B,None),'fine':(num(.0048,.02),.0075),'melt':(num(.001,.05),.014),'mirror':(YES,True)}),
 'eye':('A living eye, and the other one on the other side. lid gives it eyelids; open 0 is sleepy and .5 wide; tilt gives a mood.',{'at':(P,...),'r':(num(.008,.2),...),'iris':(('colour',),...),'white':(('colour',),'#f7f2ea'),'lid':(M,None),'open':(num(0,1),.15),'tilt':(num(-2,2),0),'look':(P,[1,0,0]),'mirror':(YES,True)}),
 'scales':('Rows of feathers, scales or plates on a skin or cloth, each over the next. ms gives several materials in turn.',{'on':(ON,...),'where':(WHERE,...),'size':(('pair',.014,.4),...),'m':(M,None),'ms':(('list',M,1,6),None),'lift':(num(0,.03),.004),'point':(num(0,1),.35),'curl':(num(-1,2),.22),'thick':(num(.001,.02),.0035)}),
}
FINISH={'color':('colour',),'rough':num(0,1),'metal':num(0,1),'cloth':num(0,1),'shine':num(0,1),'glow':num(0,6)}
def says(k):
    n=k[0];return {'num':lambda:f'{k[1]} to {k[2]}','whole':lambda:f'whole, {k[1]} to {k[2]}','point':lambda:'[x,y,z]','pair':lambda:'two numbers','triple':lambda:'three numbers','stuff':lambda:'material','bone':lambda:'joint','part':lambda:'part of the body','yes':lambda:'true or false','where':lambda:'formula','made':lambda:'name of a piece','new':lambda:'a name for it','flare':lambda:'three formulas or {"below","by"}','colour':lambda:'colour','shapes':lambda:'list','paint':lambda:'[{"where":formula,"m":material}]','list':lambda:f'{k[2]} to {k[3]} of: '+says(k[1])}[n]()
def guide():
    return '\n'.join(f'- {n}: {t} '+'; '.join(f'{f} ({says(k)}'+('' if d is ... else ', optional' if d is None else f', {json.dumps(d)}')+')' for f,(k,d) in F.items()) for n,(t,F) in STEPS.items())
def colour(v,w):
    if not isinstance(v,str) or not re.fullmatch('#[0-9a-fA-F]{6}',v):raise Wrong(f'{w} must look like #a1b2c3')
    return v
def check(d,slot='top'):
    """Everything that is wrong, or nothing, and the steps in the order they are made, with every loop written out."""
    bad=[];out={'materials':{},'steps':[]}
    if not isinstance(d,dict):return ['the design must be an object with materials and steps'],out
    for k in d:
        if k not in('materials','let','steps'):bad.append(f'unknown field {str(k)[:30]}: a design has materials, let and steps')
    ms=d.get('materials')
    if not isinstance(ms,dict) or not 1<=len(ms)<=20:bad.append('materials must hold 1 to 20 of them');ms={}
    for n,m in ms.items():
        try:
            if not re.fullmatch('[A-Za-z][A-Za-z0-9_-]{0,23}',n) or not isinstance(m,dict):raise Wrong(f'materials.{str(n)[:30]} must have a short name and be an object')
            if 'color' not in m:raise Wrong(f'materials.{n} needs color')
            for k,v in m.items():
                if k not in FINISH:raise Wrong(f'materials.{n} has no {str(k)[:30]}. It has: '+', '.join(FINISH))
                if k=='color':colour(v,f'materials.{n}.color')
                elif not isinstance(v,(int,float)) or isinstance(v,bool) or not FINISH[k][1]<=v<=FINISH[k][2]:raise Wrong(f'materials.{n}.{k} must be a number from {FINISH[k][1]} to {FINISH[k][2]}')
            out['materials'][n]=m
        except Wrong as e:bad.append(str(e))
    base=('x','y','z','t','zone');lets={};l=d.get('let',{})
    if not isinstance(l,dict) or len(l)>30:bad.append('let must be an object of up to 30 named formulas');l={}
    for n,s in l.items():
        try:
            if not re.fullmatch('[a-z][a-z0-9_]{0,23}',n) or n in base or n in FN or n in ZONES or n in('and','or','not','in','if','else','i','j','s'):raise Wrong(f'let.{str(n)[:30]} is not a free name')
            lets[n]=formula(s,base,f'let.{n}',lets)
        except Wrong as e:bad.append(str(e))
    made={};count=[0];balls=[0]
    def value(k,v,w,env):
        n=k[0]
        if n in('num','whole'):
            f=formula(v,tuple(env),w);r=f(env)
            if isinstance(r,bool) or not isinstance(r,(int,float)) or not math.isfinite(r) or not k[1]-1e-9<=r<=k[2]+1e-9:raise Wrong(f'{w} must be {says(k)}'+(f'; it came out as {round(r,4)}' if isinstance(r,(int,float)) else ''))
            return int(round(r)) if n=='whole' else r
        if n in('point','pair','triple'):
            c={'point':3,'pair':2,'triple':3}[n];a,b=(k[1],k[2]) if n!='point' else (-2,2)
            if not isinstance(v,list) or len(v)!=c:raise Wrong(f'{w} must be a list of {c} numbers')
            return tuple(value(num(a,b) if c==3 or n!='point' else num(a,b),q,f'{w}[{i}]',env) for i,q in enumerate(v))
        if n=='list':
            if not isinstance(v,list) or not k[2]<=len(v)<=k[3]:raise Wrong(f'{w} must be a list of {k[2]} to {k[3]}')
            return [value(k[1],q,f'{w}[{i}]',env) for i,q in enumerate(v)]
        if n=='yes':
            if not isinstance(v,bool):raise Wrong(f'{w} must be true or false')
            return v
        if n=='stuff':
            if v not in ms:raise Wrong(f'{w}: there is no material {str(v)[:30]}')
            return v
        if n=='colour':return colour(v,w)
        if n=='bone':
            if isinstance(v,str) and 's' in env and v.startswith('Side'):v=('Left' if env['s']>0 else 'Right')+v[4:]
            if v not in JOINTS:raise Wrong(f'{w} must be a joint: '+', '.join(JOINTS)+'. In a step with sides, SideHand is the hand of that side')
            return v
        if n=='part':
            if v not in PARTS:raise Wrong(f'{w} must be one of '+', '.join(PARTS))
            return v
        if n=='new':
            if not isinstance(v,str) or not re.fullmatch('[a-z][a-z0-9_-]{0,30}',v):raise Wrong(f'{w} must be a name in small letters')
            return v
        if n=='made':
            if not isinstance(v,str) or v not in made:raise Wrong(f'{w}: nothing called {str(v)[:30]} was made before this step. So far: '+(', '.join(made) or 'nothing'))
            return v
        if n=='where':return (formula(v,(*base,*env),w,lets),dict(env))
        if n=='flare':
            if isinstance(v,dict) and set(v)<={'below','by','where'} and 'below' in v and 'by' in v:return ('wide',value(num(0,2),v['below'],w+'.below',env),value(num(-1,1.5),v['by'],w+'.by',env),(formula(v['where'],(*base,*env),w+'.where',lets),dict(env)) if 'where' in v else None)
            if not isinstance(v,list) or len(v)!=3:raise Wrong(f'{w} must be three formulas, or below and by')
            return ('move',[formula(q,(*base,*env),f'{w}[{i}]',lets) for i,q in enumerate(v)],dict(env))
        if n=='paint':
            if not isinstance(v,list) or not 1<=len(v)<=12 or not all(isinstance(q,dict) and set(q)=={'where','m'} for q in v):raise Wrong(f'{w} must be a list of {{"where":formula,"m":material}}')
            return [(formula(q['where'],(*base,*env),f'{w}[{i}].where',lets),dict(env),value(M,q['m'],f'{w}[{i}].m',env)) for i,q in enumerate(v)]
        if n=='shapes':
            if not isinstance(v,list) or not 1<=len(v)<=40:raise Wrong(f'{w} must be a list of 1 to 40 shapes')
            o=[]
            for i,q in enumerate(v):
                u=f'{w}[{i}]'
                if isinstance(q,dict) and 'ball' in q and set(q)<={'ball','r','turn'} and 'r' in q:
                    r=q['r'] if isinstance(q['r'],list) else [q['r']]*3;o.append(('ball',value(P,q['ball'],u+'.ball',env),value(('triple',.003,.7),r,u+'.r',env),*([value(P,q['turn'],u+'.turn',env)] if 'turn' in q else [])))
                elif isinstance(q,dict) and set(q)=={'limb'}:
                    if not isinstance(q['limb'],list) or not 2<=len(q['limb'])<=16 or not all(isinstance(a,list) and len(a)==4 for a in q['limb']):raise Wrong(f'{u}.limb must be 2 to 16 points [x,y,z,r]')
                    l=[(*value(P,a[:3],f'{u}.limb[{j}]',env),value(num(.004,.5),a[3],f'{u}.limb[{j}][3]',env)) for j,a in enumerate(q['limb'])];balls[0]+=sum(2+math.dist(a[:3],b[:3])/max(.004,min(a[3],b[3])*.35) for a,b in zip(l,l[1:]))*2
                    if balls[0]>BALLS:raise Wrong(f'{u}: the limbs of this design are too long for how thin they are. Use tube for thin things')
                    o.append(('limb',l))
                else:raise Wrong(f'{u} must be {{"ball":[x,y,z],"r":[rx,ry,rz]}} or {{"limb":[[x,y,z,r],...]}}')
            return o
    def run(l,w,env,deep):
        if not isinstance(l,list) or not l:raise Wrong(f'{w} must be a list of steps')
        for i,p in enumerate(l):
            u=f'{w}[{i}]'
            try:
                if not isinstance(p,dict):raise Wrong(f'{u} must be an object')
                if 'steps' in p:
                    odd=set(p)-{'steps','times','count','sides'}
                    if odd or deep>3 or not('times' in p or p.get('sides') is True):raise Wrong(f'{u}: a loop has steps and times, sides true, or both')
                    t=p.get('times',1);c=p.get('count','i')
                    if not isinstance(t,int) or isinstance(t,bool) or not 1<=t<=60:raise Wrong(f'{u}.times must be 1 to 60')
                    if c not in('i','j') or c in env and 'times' in p:raise Wrong(f'{u}.count must be i or j, and another one inside a loop')
                    for s in((1,-1) if p.get('sides') is True else (None,)):
                        for a in range(t):run(p['steps'],u+'.steps',{**env,**({'s':s} if s else {}),**({c:a} if 'times' in p else {})},deep+1)
                    continue
                n=p.get('do')
                if n not in STEPS:raise Wrong(f'{u}: unknown step {str(n)[:30]}. Known: '+', '.join(STEPS))
                F=STEPS[n][1];q={'do':n,'w':u};u=f'{u} ({p["as"] if isinstance(p.get("as"),str) else n})'
                for k in p:
                    if k!='do' and k not in F:raise Wrong(f'{u}: {n} has no {str(k)[:30]}. It has: '+', '.join(F))
                for k,(c,start) in F.items():
                    if p.get(k) is not None:q[k]=value(c,p[k],f'{u}.{k}',env)
                    elif start is ...:raise Wrong(f'{u}: {n} needs {k}')
                    else:q[k]=start
                if n in('ball','disc','box'):
                    if q['front'] or q['back']:
                        if not q['on'] or q['at'] or q['front'] and q['back']:raise Wrong(f'{u}: front or back needs on, and no at')
                    elif not q['at']:raise Wrong(f'{u}: {n} needs at, or on with front or back')
                if n=='scales' and not q['m'] and not q['ms']:raise Wrong(f'{u}: scales needs m or ms')
                if n=='skirt' and q['top']-q['bottom']<.03:raise Wrong(f'{u}: top must be above bottom')
                if n in('cut','skirt') and made[q['from']]!='form':raise Wrong(f'{u}.from must name a form')
                if n in('hem',) and made[q['on']] not in('cut','skirt'):raise Wrong(f'{u}.on must name a cut or a skirt')
                if n=='form' and slot=='body' and not q['of']:raise Wrong(f'{u}: a character of your own has no body under it. Name your flesh in of')
                if n=='form' and q['of'] and any(made[o]!='flesh' for o in q['of']):raise Wrong(f'{u}.of names pieces made with flesh')
                if q.get('as'):made[q['as']]=n
                count[0]+=1
                if count[0]>MOST:raise Wrong(f'more than {MOST} steps after repeating')
                out['steps'].append(q)
            except Wrong as e:
                if len(bad)<12 and str(e) not in bad:bad.append(str(e))
                if count[0]>MOST:return
    try:run(d.get('steps'),'steps',{},0)
    except Wrong as e:bad.append(str(e))
    if not bad and all(q['do']=='form' for q in out['steps']):bad.append('nothing is made: a form alone is not seen')
    if not bad and slot=='body' and not any(q['do']=='flesh' and not q['bone'] for q in out['steps']):bad.append('a character needs its own body: a flesh without bone')
    return bad[:12],out
def load(folder):
    """The make(k) of a design.json."""
    d=json.load(open(os.path.join(folder,'design.json'),encoding='utf8'));p=json.load(open(os.path.join(folder,'outfit.json'),encoding='utf8'));bad,g=check(d,p.get('slot','top'))
    if bad:raise SystemExit('design.json: '+'; '.join(bad))
    return lambda k:sew(k,g)
def sew(k,g):
    import bpy,bmesh
    from mathutils import Vector,Matrix
    m={};made={}
    def stuff(n):
        if n is None:return None
        if n not in m:q=dict(g['materials'][n]);m[n]=k.mat(q.pop('color'),**q)
        return m[n]
    def test(f,all_=True):
        fn,env=f;return lambda p,z='',t=0:bool(fn({**env,'x':p.x,'y':p.y,'z':p.z,'t':t,'zone':z}))
    def spot(q):
        """Where a small part goes, and which way it looks."""
        on=made.get(q['on']) if q.get('on') else None;face=Vector(q['facing']) if q.get('facing') else None
        if on is None:c=Vector(q['at']);return c+(face.normalized()*q['lift'] if face and face.length>0 else Vector((0,0,q['lift']))),face
        c,d=k.front(on,*q['front']) if q.get('front') else k.back(on,*q['back']) if q.get('back') else k.on(on,q['at']);return c+d*q['lift'],face or d
    for q in g['steps']:
        n=q['do'];o=None
        try:
            if n=='form':o=k.form(out=q['out'],fine=q['fine'],smooth=q['smooth'],**({'parts':[made[x] for x in q['of']]} if q['of'] else {'parts':q['body']} if q['body'] else {}))
            elif n=='cut':
                f=q['flare'];move=None
                if f and f[0]=='wide':
                    only=test(f[3]) if f[3] else lambda *a:True;top,by=f[1],f[2]
                    def move(p,z,t):
                        v=Vector((p.x,p.y*.8,0));return v.normalized()*(top-p.z)*by if p.z<top and v.length>1e-6 and only(p,z,t) else None
                elif f:
                    def move(p,z,t,f=f):e={**f[2],'x':p.x,'y':p.y,'z':p.z,'t':t,'zone':z};return Vector([max(-.4,min(.4,float(a(e)))) for a in f[1]])
                o=k.cut(made[q['from']],test(q['where']),stuff(q['m']),thick=q['thick'],flare=move,name=q['as'],folds=q['folds'])
            elif n=='skirt':o=k.skirt(made[q['from']],q['top'],q['bottom'],stuff(q['m']),flare=q['flare'],open=q['open'],waves=q['waves'],thick=q['thick'],out=q['out'],name=q['as'])
            elif n=='hem':k.hem(made[q['on']],stuff(q['m']),r=q['r'],where=test(q['where']) if q['where'] else None)
            elif n=='seam':k.seam(made[q['on']],q['points'],stuff(q['m']),r=q['r'],out=q['out'],closed=q['closed'])
            elif n=='patch':k.patch(made[q['on']],q['at'],q['size'],stuff(q['m']),thick=q['thick'],turn=q['turn'],round=q['round'])
            elif n=='ball':c,d=spot(q);k.ball(c,q['r'],stuff(q['m']),d,squash=q['squash'],bone=q['bone'])
            elif n=='disc':c,d=spot(q);k.disc(c,d or Vector((0,0,1)),q['r'],q['h'],stuff(q['m']),bone=q['bone'],sides=q['sides'])
            elif n=='box':c,d=spot(q);k.box(c,q['size'],stuff(q['m']),d,bone=q['bone'],round=q['round'])
            elif n=='tube':
                l=[Vector(p) for p in q['points']]
                if q['on']:l=[c+d*q['lift'] for c,d in(k.on(made[q['on']],p) for p in l)]
                k.tube(l,q['r'],stuff(q['m']),closed=q['closed'],bone=q['bone'],sides=10)
            elif n=='ring':
                f=Vector(q['facing']);f=f if f.length>1e-6 else Vector((0,0,1));B_=f.to_track_quat('Z','Y').to_matrix();c=Vector(q['at']);N=44;k.tube([c+B_@Vector((q['radius']*q['wide']*math.cos(a*math.tau/N),q['radius']*math.sin(a*math.tau/N),0)) for a in range(N)],q['r'],stuff(q['m']),closed=True,bone=q['bone'],sides=10)
            elif n=='turned':
                r=q['ribs'];N=max(56,min(180,int(r[0])*4)) if r else 64;a,b,c=[math.radians(v) for v in q['tilt']];X=Matrix.Translation(q['at'])@Matrix.Rotation(c,4,'Z')@Matrix.Rotation(b,4,'Y')@Matrix.Rotation(a,4,'X');bm=bmesh.new();rings=[]
                for e,z in q['profile']:
                    ring=[]
                    for i in range(N):
                        t=i*math.tau/N;w=max(0,e)+(r[1]*abs(math.cos(t*int(r[0])/2)) if r else 0);ring.append(bm.verts.new(X@Vector((w*q['deep']*math.cos(t),w*math.sin(t),z))))
                    rings.append(ring)
                for u,v in zip(rings,rings[1:]):
                    for i in range(N):bm.faces.new((u[i],u[(i+1)%N],v[(i+1)%N],v[i]))
                if q['ends']:
                    for u in(rings[0],rings[-1]):bm.faces.new(u)
                bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);me=bpy.data.meshes.new('turned');bm.to_mesh(me);bm.free();k.add(k._obj(me,'turned',stuff(q['m'])),bone=q['bone'])
            elif n=='flesh':
                pt=None
                if q['paint']:
                    L=[(test((f,env)),stuff(s)) for f,env,s in q['paint']];pt=lambda p,z,t,L=L:next((s for f,s in L if f(p,z,t)),None)
                o=k.flesh(q['shapes'],stuff(q['m']),paint=pt,bone=q['bone'],fine=q['fine'],melt=q['melt'],mirror=q['mirror'],name=q['as'] or 'flesh')
            elif n=='eye':k.eye(q['at'],q['r'],q['iris'],white=q['white'],lid=stuff(q['lid']),open=q['open'],tilt=q['tilt'],look=q['look'],mirror=q['mirror'])
            elif n=='scales':
                w,h=q['size'];s=[stuff(x) for x in q['ms']] if q['ms'] else None;k.scales(made[q['on']],test(q['where']),(w,h),stuff(q['m']),lift=q['lift'],point=q['point'],curl=q['curl'],thick=q['thick'],mats=s)
        except SystemExit as e:raise SystemExit(f'design.json: {q["w"]} ({q.get("as") or n}): '+str(e).replace('Print k.zones() and look at the test again','Look at the formula and the heights of the zones again'))
        if q.get('as') and o is not None:made[q['as']]=o
