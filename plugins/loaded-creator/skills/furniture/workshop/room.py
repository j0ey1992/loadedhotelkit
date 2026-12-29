"""Paints the walls and floor of a room, from the hotel's own viewpoint. Called by loaded.py room; makers do not change this file.
room/design.py builds with everything in kit.py and parts.py, plus the helpers here, in tiles: tile (x,y) has its middle at (x,y), x runs down to the right, y down to the left.
The walls stand behind the floor: the left one along x=-.5, the right one along y=-.5. Level 0 of the floor is z=0, each level is .8165 higher.
The picture reaches HEIGHT tiles up (4.4 without it) and ends BELOW dots under the front corner of the floor (44 without it, 32 dots are one step down; 160 at most). Whatever is lower is cut off: rocks or a cellar under the floor need a larger BELOW.
A view outside (sky, sea, mountains, a town) is one flat picture behind everything: give the two back walls the material view('sky', ...). A picture on a wall in the normal way is squeezed by the slanted wall, and a round moon turns oval."""
import sys,os,re,json,math,struct,importlib.util
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy
LEVEL=.8165
def paint(project,folder,draft=False,say=print):
    try:from PIL import Image
    except ImportError:raise SystemExit(f'This Blender has no Pillow, which the last step needs. Put it in first: "{sys.executable}" -m pip install pillow')
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kit,parts
    from kit import Item,Vector,box,lin,pi
    S=bpy.context.scene;wf=os.path.join(project,'world.json');world=json.load(open(wf,encoding='utf8'));rows=world['rows'];D=len(rows);W=len(rows[0]);kit.M.clear()
    sp=importlib.util.spec_from_file_location('design',os.path.join(folder,'design.py'));d=importlib.util.module_from_spec(sp);used=[]
    def bx(x0,x1,y0,y1,z0,z1,m,r=.02,**k):
        "A block from x0 to x1, y0 to y1, z0 to z1."
        return box(abs(x1-x0),abs(y1-y0),z1-z0,(x0+x1)/2,-(y0+y1)/2,z0,m,r,**k)
    def area(at,to,w,h,power,color='#fff1dc',mirrored=False):
        "A soft light from one point towards another."
        q=lambda v:Vector((v[0],-v[1],v[2]));l=bpy.data.lights.new('a','AREA');l.shape='RECTANGLE';l.size=w;l.size_y=h;l.energy=power;l.color=lin(color)[:3];o=bpy.data.objects.new('a',l);o.location=q(at);o.rotation_euler=(q(to)-q(at)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);o.visible_camera=False;o.visible_glossy=mirrored;return o
    def lamp(x,y,z,power,color='#ffc98a',r=.15):
        "A small light, for a wall lamp or a lit niche."
        l=bpy.data.lights.new('p','POINT');l.energy=power;l.color=lin(color)[:3];l.shadow_soft_size=r;o=bpy.data.objects.new('p',l);o.location=(x,-y,z);S.collection.objects.link(o);o.visible_glossy=False;return o
    def sky(color,strength):
        "The even light from everywhere."
        w=S.world or bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin(color);b.inputs[1].default_value=strength;used.append(1)
    def studio(warm='#ffe9cf',cool='#cdd9ff',strength=1):
        "The hotel's usual room light. Use it, or place your own."
        k=(max(W,D)/12)**2*strength;sky('#e4e2f2',.34*strength);area((W*.35,D+7,11),(W*.45,D*.3,0),9,6,1500*k,warm);area((W+7,D*.35,10),(W*.3,D*.4,0),8,6,800*k,cool);area((W*.5,D*.5,13),(W*.5,D*.5,0),W*.8,D*.8,420*k,'#ffffff')
    def view(name,colours,glow=1):
        "What is outside: colours from the bottom of the picture to its top, or the name of a picture file of yours beside design.py that is as wide and high as the whole room picture. It shines by itself and stays round and straight on both walls."
        m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;l=m.node_tree.links;n.clear();e=n.new('ShaderNodeEmission');e.inputs[1].default_value=glow;l.new(e.outputs[0],n.new('ShaderNodeOutputMaterial').inputs[0]);c=n.new('ShaderNodeTexCoord')
        if isinstance(colours,str):
            t=n.new('ShaderNodeTexImage');t.image=bpy.data.images.load(os.path.join(folder,colours));t.extension='EXTEND';l.new(c.outputs['Window'],t.inputs[0]);l.new(t.outputs[0],e.inputs[0])
        else:
            s=n.new('ShaderNodeSeparateXYZ');l.new(c.outputs['Window'],s.inputs[0]);r=n.new('ShaderNodeValToRGB');q=r.color_ramp.elements
            while len(q)<len(colours):q.new(.5)
            for i,h in enumerate(colours):q[i].position=i/max(1,len(colours)-1);q[i].color=lin(h)
            l.new(s.outputs[1],r.inputs[0]);l.new(r.outputs[0],e.inputs[0])
        return m
    def floors():
        "Every tile there is: (x, y, height of its surface)."
        return [(x,y,int(c)*LEVEL) for y,r in enumerate(rows) for x,c in enumerate(r) if c!='x']
    for k,v in dict(bx=bx,area=area,lamp=lamp,sky=sky,studio=studio,floors=floors,view=view,W=W,D=D,LEVEL=LEVEL).items():setattr(kit,k,v)
    it=Item('room',0,0,4);it.glow=[];it.never=set();it.near=1;it.away=False;sp.loader.exec_module(d);d.make()
    if not used and not any(o.type=='LIGHT' for o in bpy.data.objects):studio()
    if getattr(it,'outside',False):  # scenery ends where the walls end
        top=float(getattr(d,'HEIGHT',4.4))-.12
        for V in([(-.62,-(D-.35),-40),(-.62,-(D+90),-40),(-.62,-(D+90),90),(-.62,-(D-.35),90)],[(-.62,90,top),(-.62,-(D+90),top),(-.62,-(D+90),90),(-.62,90,90)],[(W-.35,.62,-40),(W+90,.62,-40),(W+90,.62,90),(W-.35,.62,90)],[(-90,.62,top),(W+90,.62,top),(W+90,.62,90),(-90,.62,90)],[(-.62,.62,-.4),(-.62,-(D+90),-.4),(-.62,-(D+90),-90),(-.62,.62,-90)],[(-.62,.62,-.4),(W+90,.62,-.4),(W+90,.62,-90),(-.62,.62,-90)]):
            m=bpy.data.meshes.new('cut');m.from_pydata(V,[],[(0,1,2,3)]);o=bpy.data.objects.new('cut',m);S.collection.objects.link(o);o.is_holdout=True;o.visible_shadow=o.visible_diffuse=o.visible_glossy=o.visible_transmission=False
    P0=32*math.sqrt(2);cu=Vector((-.5/math.sqrt(2),.5/math.sqrt(2),math.cos(pi/6)));cd=Vector((math.cos(pi/6)/math.sqrt(2),-math.cos(pi/6)/math.sqrt(2),.5));cr=Vector((1,1,0))/math.sqrt(2)
    top=float(getattr(d,'HEIGHT',4.4));l,r=-D*32-52,W*32+52;t,b=round(-top*39.1918-64),round((W+D)*16+min(160,max(44,float(getattr(d,'BELOW',44)))));w,h=r-l,b-t
    small=os.environ.get('LOADED_ROOM')=='chat'  # the hotel's own painter shares its computer with the game
    k=1 if draft else min(1.75 if small else 2.25,math.sqrt(max(3.6e6,min(7e6 if small else 14e6,w*h*1.7))/(w*h)));c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=max(w,h)/P0;c.clip_end=400;o=bpy.data.objects.new('c',c);o.location=cr*((l+r)/2/P0)-cu*((t+b)/2/P0)+cd*120;o.rotation_euler=(pi/3,0,pi/4);S.collection.objects.link(o);S.camera=o
    R=S.render;R.engine='CYCLES';R.resolution_x=round(w*k);R.resolution_y=round(h*k);R.film_transparent=True;S.view_settings.view_transform='Standard';R.image_settings.file_format='PNG';R.image_settings.color_mode='RGBA';R.image_settings.compression=90
    C=S.cycles;kit.device();C.samples=20 if draft else 40 if small else 72;C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.max_bounces=5;C.sample_clamp_indirect=4;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=1.1
    out=os.path.join(folder,'out');os.makedirs(out,exist_ok=True);png=os.path.join(out,'draft.png' if draft else 'room.png');R.filepath=png
    import time;began=last=time.time()
    def progress(*a):
        nonlocal last
        q=re.search(r'Sample (\d+)/(\d+)',' '.join(str(x) for x in a))
        if q and time.time()-last>30:
            last=time.time();i,n=map(int,q.groups());left=(last-began)/max(i,1)*(n-i);say(f'Painting: {i*100//n}%, about {max(1,round(left/60))} min to go')
    bpy.app.handlers.render_stats.append(progress);say(f'Painting {R.resolution_x} by {R.resolution_y} dots.');bpy.ops.render.render(write_still=True)
    # The picture travels as an ordinary model file: one flat sheet whose corners are the picture's place in the room, in the game's dots.
    webp=png[:-4]+'.webp';Image.open(png).save(webp,quality=93,method=5,exact=False);data=open(webp,'rb').read();pos=struct.pack('<12f',l,-b,0,r,-b,0,r,-t,0,l,-t,0);uv=struct.pack('<8f',0,1,1,1,1,0,0,0);ix=struct.pack('<6H',0,1,2,0,2,3);bin_=pos+uv+ix;at=len(bin_);bin_+=data;bin_+=b'\0'*(-len(bin_)%4)
    g={'asset':{'version':'2.0','generator':'Loaded Hotel workshop'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':'LS_Picture','mesh':0}],'meshes':[{'primitives':[{'attributes':{'POSITION':0,'TEXCOORD_0':1},'indices':2,'material':0}]}],
       'materials':[{'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0},'alphaMode':'BLEND'}],'textures':[{'source':0}],'images':[{'bufferView':3,'mimeType':'image/webp'}],
       'accessors':[{'bufferView':0,'componentType':5126,'count':4,'type':'VEC3','min':[l,-b,0],'max':[r,-t,0]},{'bufferView':1,'componentType':5126,'count':4,'type':'VEC2'},{'bufferView':2,'componentType':5123,'count':6,'type':'SCALAR'}],
       'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':48},{'buffer':0,'byteOffset':48,'byteLength':32},{'buffer':0,'byteOffset':80,'byteLength':12},{'buffer':0,'byteOffset':at,'byteLength':len(data)}],'buffers':[{'byteLength':len(bin_)}]}
    j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4);os.makedirs(os.path.join(project,'assets'),exist_ok=True);f=os.path.join(project,'assets','room.glb')
    open(f,'wb').write(struct.pack('<III',0x46546C67,2,28+len(j)+len(bin_))+struct.pack('<II',len(j),0x4E4F534A)+j+struct.pack('<II',len(bin_),0x004E4942)+bin_)
    world=json.load(open(wf,encoding='utf8'))  # again: somebody may have worked on it while this was painted
    if world['rows']!=rows:say('The floor plan changed while this was painted: paint it again.')
    if world.get('shell')!='room':
        world['shell']='room';world['skyline']=False;json.dump(world,open(wf,'w',encoding='utf8'),indent=2,ensure_ascii=False)
    return png,len(data)
