"""The fitting room: puts an outfit on the hotel's real character, looks at it from all sides and in every move, and packs it.

  python loaded.py run <this file> new <name>           a new outfit in outfits/<name>, started from the example
  python loaded.py run <this file> new <name> conservatory  a coat for the Lioness, puddle a coat for the Cub, porter (the usual start) a jacket for the Lion
  python loaded.py run <this file> new <name> night-owl a whole character of your own, started from that example
  python loaded.py run <this file> draft <name>         front and back, seconds
  python loaded.py run <this file> show <name>          eight sides, and walking, sitting, waving and dancing, beside the hotel's own clothes
  python loaded.py run <this file> pack <name>          checks everything and writes send/<name>.zip
"""
import sys,os,json,math,shutil,importlib.util
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import tailor
sys.path.append(os.path.join(H,'..','..','furniture','workshop'))
from progress import keep,leave
BODY=os.path.join(H,'..','body');ALWAYS=('Face','Ears','Muzzle','Nose','Chin','Mouth','Calm L','Calm brow L','Calm R','Calm brow R','Hands','Crown','Side locks','Chin locks','Nape','Crest','Tail')
# What the hotel lets each kind hide. The same list stands in the hotel's own check.
MAY={'top':['Resort jacket','Torso','Upper arms','Forearms','Cuffs','Neck','Belt'],'bottoms':['Palm shorts','Belt','Legs','Ankles'],'shoes':['Court trainers','Paws','Ankles'],'hat':['Crest'],'accessory':['Prism shades'],'body':[]}
OWN={'top':('Resort jacket','Torso','Upper arms','Forearms','Cuffs'),'bottoms':('Palm shorts','Belt','Legs','Ankles'),'shoes':('Court trainers',),'hat':(),'accessory':('Prism shades',),'body':()}
POSES=[('Walk',.25),('Walk',.75),('Sit',.5),('Wave',.3),('Dance',.3),('Dance',.7)]
stop=lambda t:sys.exit('STOP: '+t)
def load(d,p):
    bpy.ops.wm.read_factory_settings(use_empty=True);f=os.path.join(BODY,p.get('for','lion')+'.glb')
    if not os.path.isfile(f):stop('there is no body for '+p.get('for','lion'))
    bpy.ops.import_scene.gltf(filepath=f);arm=next(o for o in bpy.data.objects if o.type=='ARMATURE');arm.data.pose_position='REST'
    if arm.animation_data:
        for t in list(arm.animation_data.nla_tracks):arm.animation_data.nla_tracks.remove(t)
        arm.animation_data.action=None
    A={a.name:a for a in bpy.data.actions};body={}
    for o in [o for o in bpy.data.objects if o.type=='MESH']:
        if any(m.type=='ARMATURE' for m in o.modifiers):body[o.name]=o
        else:bpy.data.objects.remove(o,do_unlink=True)
    # under a jacket the hotel draws his waist and the back of his shorts a little slimmer
    st=lambda y,a,b:(lambda t:t*t*(3-2*t))(max(0,min(1,(y-a)/(b-a))))
    for n,f in(('Torso',lambda x,y:st(y,.59,.485)*st(.018-x,0,.083)),('Palm shorts',lambda x,y:st(y,.38,.486)*st(.025-x,0,.12))):
        o=body.get(n)
        if o and p.get('for','lion')=='lion' and p.get('slot')!='bottoms':
            for v in o.data.vertices:c=v.co;t=f(c.x,c.z);v.co=(c.x*(1-(.29 if n=='Torso' else .28)*t),c.y*(1-(.16 if n=='Torso' else .14)*t),c.z-(0 if n=='Torso' else .016*t))
    k=tailor.Tailor(arm,body);k.folder=d;k.solid=p.get('for','lion')=='lion';k.whole=p.get('slot')=='body';return k,A
def dress(d,p,along=False):
    k,A=load(d,p);sys.path.insert(0,d);s=importlib.util.spec_from_file_location('design',os.path.join(d,'design.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m);m.make(k);k.shade();k.fit();hides=set(p.get('hides',OWN[p['slot']]))
    if along:  # other pieces of the same set, only to look at them together
        mine=k.made;k.own=len(mine)
        for n in p.get('with',[]):
            e=os.path.abspath(os.path.join('outfits',n));q=json.load(open(os.path.join(e,'outfit.json')));sys.path.insert(0,e);sys.modules.pop('design',None);s=importlib.util.spec_from_file_location('design',os.path.join(e,'design.py'));m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
            k.made=[];k.folder=e;m.make(k);k.shade();k.fit();mine+=k.made;hides|=set(q.get('hides',OWN[q['slot']]))
        k.made=mine;k.folder=d
    lion=[n for n in list(ALWAYS)+[x for v in OWN.values() for x in v]+['Neck']+([] if k.solid else ['Paws']) if n in k.body and n!='Upper arms'];k.lion=lion
    k.top=p['slot']=='top';k.wear=[] if k.whole else [n for n in list(ALWAYS)+[x for v in OWN.values() for x in v]+['Neck']+([] if k.solid else ['Paws']) if n in k.body and n not in hides and not(n=='Upper arms' and k.solid)]
    return k,A
def pose(k,A,name,t):
    a=k.arm
    if not name:a.data.pose_position='REST';bpy.context.view_layer.update();return
    a.data.pose_position='POSE';x=A[name];a.animation_data_create();a.animation_data.action=x
    if hasattr(x,'slots') and x.slots:a.animation_data.action_slot=x.slots[0]
    s,e=x.frame_range;f=s+(e-s)*t;bpy.context.scene.frame_set(int(f),subframe=f-int(f));bpy.context.view_layer.update()
def light():
    S=bpy.context.scene;lin=tailor.lin
    def area(loc,to,w,p,c):
        q=bpy.data.lights.new('a','AREA');q.size=w;q.energy=p;q.color=lin(c);o=bpy.data.objects.new('a',q);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o)
    area((3.2,-2.4,3.6),(0,0,.6),1.2,150,'#fff1dc');area((-2.6,2.6,2.6),(0,0,.7),1.6,95,'#cfdcff');area((4,2.5,1),(0,0,.6),3,26,'#ffeede')
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=(*lin('#e6e0ea'),1);b.inputs[1].default_value=.42
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=1.34;o=bpy.data.objects.new('c',c);S.collection.objects.link(o);S.camera=o
    R=S.render;R.engine='CYCLES';R.film_transparent=True;R.image_settings.color_mode='RGBA';S.view_settings.view_transform='Standard';S.cycles.use_denoising=True;R.use_persistent_data=True
    try:  # a cloud computer often says it has more processors than it gives us; asking for all of them is far slower
        q,per=open('/sys/fs/cgroup/cpu.max').read().split();n=len(os.sched_getaffinity(0)) if q=='max' else max(1,round(int(q)/int(per)));R.threads_mode='FIXED';R.threads=n
    except(OSError,ValueError,AttributeError):pass
    for kind in('OPTIX','CUDA','METAL','HIP'):
        try:
            q=bpy.context.preferences.addons['cycles'].preferences;q.compute_device_type=kind;q.get_devices()
            if any(x.type==kind for x in q.devices):
                for x in q.devices:x.use=x.type==kind
                S.cycles.device='GPU';break
        except Exception:pass
    return o
def shot(cam,turn,f,size,n,up=.60):
    """turn 0 faces us; each step goes an eighth around him, seen a little from above like in the hotel."""
    a=turn*math.pi/4-math.pi/2;d=Vector((math.cos(a)*math.cos(math.pi/6),math.sin(a)*math.cos(math.pi/6),.5));cam.location=Vector((0,0,up))+d*6;cam.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    R=bpy.context.scene.render;R.resolution_x=R.resolution_y=size;bpy.context.scene.cycles.samples=n;R.filepath=f;bpy.ops.render.render(write_still=True)
def visible(k,own):
    all_=set(k.wear)|(own or set())
    if own is not None and not getattr(k,'top',False):all_|={x for v in OWN.values() for x in v}-{'Neck','Paws','Ankles','Upper arms' if k.solid else ''}
    if k.whole and own is not None:all_=set(k.lion)|{'Upper arms'}
    for n,o in k.body.items():o.hide_render=n not in all_
    for o in k.made:o.hide_render=own is not None
def through(k,A,p):
    """Where the body comes out through the cloth in a move: the share of covered skin that is outside it."""
    pose(k,A,None,0);dg=bpy.context.evaluated_depsgraph_get();cover=[o for o in k.made if o.get('rim')];kin=[n for n in k.wear if n in('Torso','Upper arms','Forearms','Legs','Neck','Palm shorts','Belt','Hands') and not(n=='Hands' and getattr(k,'falls',None)) and not(p.get('slot')=='bottoms' and n in('Hands','Forearms','Upper arms')) and p.get('slot') not in('hat','shoes')];worst=[]
    if not cover:return []
    def trees():
        dg=bpy.context.evaluated_depsgraph_get();dg.update();V=[];P=[]
        for o in cover:e=o.evaluated_get(dg);m=e.to_mesh();b=len(V);V+=[e.matrix_world@v.co for v in m.vertices];P+=[tuple(b+i for i in f.vertices) for f in m.polygons];e.to_mesh_clear()
        return BVHTree.FromPolygons(V,P)
    def skin(n):e=k.body[n].evaluated_get(bpy.context.evaluated_depsgraph_get());m=e.to_mesh();q=[(e.matrix_world@v.co,(e.matrix_world.to_3x3()@v.normal).normalized()) for v in m.vertices];e.to_mesh_clear();return q
    t=trees();under={n:[i for i,(c,d) in enumerate(skin(n)) if t.ray_cast(c+d*.0005,d,.07)[0]][::3] for n in kin}
    for name,at in POSES:
        pose(k,A,name,at);t=trees()
        for n in kin:
            if len(under[n])<30:continue
            q=skin(n);out=sum(1 for i in under[n] if not t.ray_cast(q[i][0]+q[i][1]*.0005,q[i][1],.09)[0] and t.ray_cast(q[i][0],-q[i][1],.02)[0]);worst.append((out/len(under[n]),n,name))
    return sorted(worst,reverse=True)[:3]
def sheet(rows,f,size):
    from PIL import Image,ImageDraw
    W=max(map(len,rows));o=Image.new('RGB',(W*size,len(rows)*(size+22)),'#6d7488');q=ImageDraw.Draw(o)
    for y,r in enumerate(rows):
        for x,(g,t) in enumerate(r):i=Image.open(g).convert('RGBA');o.paste(i,(x*size,y*(size+22)),i);q.text((x*size+8,y*(size+22)+size+4),t,fill='#ffffff')
    o.save(f)
def main(what,name,like='porter'):
    if like not in('porter','conservatory','puddle','night-owl'):stop('start from porter (clothes for the Lion), conservatory (the Lioness), puddle (the Cub) or night-owl (a character of your own)')
    d=os.path.join('outfits',name);out=os.path.join(d,'out');raw=os.path.join(out,'raw')
    if what=='new':
        if os.path.exists(d):stop(d+' already exists')
        shutil.copytree(os.path.join(H,'..','examples',like),d,ignore=shutil.ignore_patterns('out','__pycache__'));p=json.load(open(os.path.join(d,'outfit.json')));p.update(id=name,name=name.replace('-',' ').title(),own_work=False);json.dump(p,open(os.path.join(d,'outfit.json'),'w'),indent=1);print('Made',d,'from the example. Make it your own.');return
    if not os.path.isdir(d):stop('there is no '+d)
    p=json.load(open(os.path.join(d,'outfit.json')));os.makedirs(raw,exist_ok=True)
    if p.get('slot') not in OWN:stop('slot has to be one of '+', '.join(OWN))
    wrong=[h for h in p.get('hides',[]) if h not in MAY[p['slot']]]
    if wrong:stop(', '.join(wrong)+' can not be hidden by '+p['slot']+'. The hotel allows: '+(', '.join(MAY[p['slot']]) or 'nothing'))
    k,A=dress(os.path.abspath(d),p,what!='pack');g=lambda n:os.path.abspath(os.path.join(raw,n+'.png'))
    tris=sum(len(f.vertices)-2 for o in k.made[:getattr(k,'own',None)] for f in o.data.polygons)
    if what=='draft':
        if tris>120000:print(f'HEAVY: {tris} triangles; 120000 is the most. A coarser form or flesh (fine=.011) and fewer small parts make it lighter')
        cam=light();visible(k,None);pose(k,A,'Idle',.1);r=[]
        for t in(0.4,4.4):shot(cam,t,g(f'd{t}'),620,20 if bpy.context.scene.cycles.device=='GPU' else 10);r.append((g(f'd{t}'),''))
        sheet([r],os.path.join(out,'draft.png'),620);keep(name,'outfit',p['name'],os.path.join(out,'draft.png'));print('LOOK AT',os.path.abspath(os.path.join(out,'draft.png')));return
    bad=[]
    if tris>120000:bad.append(f'{tris} triangles; 120000 is the most. Use a coarser form (fine=.011) or fewer sides')
    if k.whole:
        q=[v.co for o in k.made for v in o.data.vertices];hi=max(v.z for v in q);lo=min(v.z for v in q);wide=max(abs(v.y) for v in q)
        print(f'{hi:.2f} high, {wide*2:.2f} wide, feet at {lo:.3f}')
        if not .95<=hi<=1.5:bad.append('a character is between .95 and 1.5 high; the Lion is 1.2')
        if abs(lo)>.02:bad.append(f'the feet stand at z {lo:.3f}; they belong on 0')
        if wide>.62:bad.append('it is too wide for one tile: keep it within .62 on each side')
    if p['slot'] in('hat','accessory') and not k.whole:
        q=[v.co for o in k.made for v in o.data.vertices];high=max((v.z*.866+math.hypot(v.x,v.y)*.5 for v in q),default=0)
        print(f'{high:.2f} tall as the hotel sees it; 1.20 is the most')
        if high>1.2:bad.append(f'it is too tall ({high:.2f}): the hotel cuts off everything over 1.20. Make it lower')
        if p['slot']=='hat':
            pose(k,A,None,0);eye={'lion':(.17,.046,1.0),'lioness':(.13,.045,1.055),'cub':(.24,.13,.93)}[p.get('for','lion')];dim=0
            for o in k.made:
                t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons])
                dim=max(dim,sum(1 for s in(-1,1) for u in(-.6,0,.6) if t.ray_cast(Vector((eye[0],eye[1]*s,eye[2])),Vector((math.cos(u)*.866,math.sin(u)*.866,.5)),1)[0]))
            if dim>2:bad.append('the brim hides the eyes: the hotel looks down on us. Make the brim narrower in front, or tilt it up and back')
    for part,n,name2 in through(k,A,p):
        print(f'{n} through the cloth in {name2}: {part*100:.1f}%')
        if part>.05:bad.append(f'{n} comes through the cloth in {name2}. Put more room under it (out=) or hide {n} in outfit.json')
    if what=='show':
        cam=light();visible(k,None);rows=[[],[],[],[]]
        pose(k,A,'Idle',.1);r=[]
        for t in(0.4,4.4):shot(cam,t,g(f'd{t}'),620,20);r.append((g(f'd{t}'),''))
        sheet([r],os.path.join(out,'draft.png'),620)
        for t in range(8):shot(cam,t,g(f'i{t}'),330,18);rows[0].append((g(f'i{t}'),'side %d'%t))
        for i,(n,at) in enumerate(POSES):pose(k,A,n,at);shot(cam,.6,g(f'p{i}'),330,18,.50 if n=='Sit' else .60);rows[1].append((g(f'p{i}'),n))
        pose(k,A,'Sit',.5);shot(cam,3.4,g('p8'),330,18,.50);rows[1].append((g('p8'),'Sit, behind'))
        # Raised arms from every side: here a sleeve shows whether it was cut right under the arm.
        up=[(n,at) for n,at in POSES if n in('Wave','Dance')]
        for i,(n,at) in enumerate((up[0],up[-1])):
            pose(k,A,n,at)
            for t in(6.6,2.6,4,5.4):shot(cam,t,g(f'u{i}{t}'),330,18);rows[2].append((g(f'u{i}{t}'),'arms up, '+{6.6:'other side',2.6:'side',4:'behind',5.4:'behind, side'}[t]))
        pose(k,A,'Idle',.1)
        for i,own in enumerate((set(OWN[p['slot']]),{'Claw'},{'Savile'},{'Varsity'},{'Trucker'})):
            if(p['slot']!='top' or p.get('for','lion')!='lion') and i:break
            visible(k,own|({'Neck'} if i else set()));shot(cam,.6,g(f'o{i}'),330,18);rows[3].append((g(f'o{i}'),"the hotel's own"))
        visible(k,None);shot(cam,.6,g('mine'),330,18);rows[3].append((g('mine'),'yours'))
        sheet(rows,os.path.join(out,'show.png'),330);sheet([[(g('i0'),''),(g('i3'),''),(g('p3'),'')]],os.path.join(out,'three.png'),330);keep(name,'outfit',p['name'],os.path.join(out,'three.png'));print('LOOK AT',os.path.abspath(os.path.join(out,'show.png')))
    for b in bad:print('REPAIR:',b)
    if what=='pack':
        if bad:stop('repair these first')
        if p.get('own_work') is not True:stop('set "own_work" to true in outfit.json when every shape and picture in it is your own work, with no brand, club, film or design of somebody else')
        see=os.path.join(out,'show.png')
        if not os.path.isfile(see) or os.path.getmtime(see)+1<max(os.path.getmtime(os.path.join(d,x)) for x in('design.py','outfit.json')):stop('the design changed after the last "show": run it again and look')
        pose(k,A,None,0)
        for a in list(bpy.data.actions):bpy.data.actions.remove(a)
        bpy.ops.object.select_all(action='DESELECT');byname={}
        for o in k.made:o.select_set(True)
        bpy.context.view_layer.objects.active=k.made[0];bpy.ops.object.join();o=bpy.context.view_layer.objects.active;o.name=p['id'];o['outfit']=json.dumps({x:p[x] for x in('id','name','for','slot','hides') if x in p});k.arm.select_set(True)
        f=os.path.abspath(os.path.join(out,p['id']+'.glb'));bpy.ops.export_scene.gltf(filepath=f,use_selection=True,export_apply=False,export_animations=False,export_extras=True,export_influence_nb=4,export_image_format='WEBP',export_vertex_color='ACTIVE',export_rest_position_armature=True);n=os.path.getsize(f)
        if n>6*2**20:stop(f'{n/2**20:.1f} MB; 6 is the most')
        import zipfile;os.makedirs('send',exist_ok=True);z=os.path.join('send',name+'.zip')
        with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as q:
            for r,ds,fs in os.walk(d):
                ds[:]=[x for x in ds if x not in('out','__pycache__') and not x.startswith('.')]
                for x in sorted(fs):
                    if os.path.splitext(x)[1] in('.py','.json','.png','.jpg','.glb','.md','.blend') and not x.startswith('.'):q.write(os.path.join(r,x),'source/'+os.path.relpath(os.path.join(r,x),d).replace(os.sep,'/'))
            q.write(os.path.join(d,'outfit.json'),'outfit.json');q.write(f,'outfit.glb');q.write(see,'show.png')
        n=os.path.getsize(z)
        if n>9*2**20:os.remove(z);stop(f'the package is {n/2**20:.1f} MB; 9 is the most')
        keep(name,'outfit',p['name'],os.path.join(out,'three.png') if os.path.isfile(os.path.join(out,'three.png')) else see,ready=True)
        print(f'Ready: {os.path.abspath(z)} ({n//1024} KB, {tris} triangles). Send it at https://loadedhotel.com/creators/send')
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
    if len(a) not in(2,3 if a[:1]==['new'] else 2) or a[0] not in('new','draft','show','pack') or not a[1].replace('-','').isalnum():stop(__doc__)
    leave(lambda:main(*a))
