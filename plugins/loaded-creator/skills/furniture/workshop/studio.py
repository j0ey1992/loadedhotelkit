"""Draws one piece from the hotel's own viewpoint, in the hotel's own light, in every turn and state. Called by loaded.py; makers do not change this file."""
import sys,os,json,math,importlib.util
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy
import numpy as np
TILE=.8165  # one step of height in the game, in tiles

def draw(folder,piece,out,dots=3,samples=24,turns=(4,2,0,6),say=print):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kit;from kit import Item,Vector,Matrix,lin
    kit.M.clear();sys.path.insert(0,folder)
    sp=importlib.util.spec_from_file_location('design',os.path.join(folder,'design.py'));D=importlib.util.module_from_spec(sp);sp.loader.exec_module(D)
    os.makedirs(out,exist_ok=True);S=bpy.context.scene;P0=32*math.sqrt(2);fp=tuple(piece['tiles']);seat=piece.get('seat');states=range(piece.get('states',1))
    cu=Vector((-.5/math.sqrt(2),.5/math.sqrt(2),math.cos(math.pi/6)));cd=Vector((math.cos(math.pi/6)/math.sqrt(2),-math.cos(math.pi/6)/math.sqrt(2),.5));cr=Vector((1,1,0))/math.sqrt(2)
    lights=[]
    def area(loc,to,w,p,c):
        d=bpy.data.lights.new('a','AREA');d.size=w;d.energy=p;d.color=lin(c)[:3];o=bpy.data.objects.new('a',d);o.location=loc;o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler();S.collection.objects.link(o);o.visible_camera=False;lights.append((o,Vector(loc),w,p))
    # the light guests have: from the upper left in front, with a cool rim behind
    area(cd*2.2-cr*4.6+Vector((0,0,5.4)),(0,0,.4),1.7,450,'#fff1dc');area(-cd*3+cr*3.4+Vector((0,0,4.4)),(0,0,.5),2.4,190,'#cfdcff');area(cd*6+cr*3,(0,0,.4),5,35,'#ffeede');area(Vector((-.15,.15,4)),(0,0,0),3.4,200,'#ffffff')
    top=lights[-1][0]
    def rig(size):
        k=max(1,size/2.2)
        for o,loc,w,p in lights:o.location=loc*k;o.data.size=w*k;o.data.energy=p*k*k
    w=bpy.data.worlds.new('w');S.world=w;w.use_nodes=True;b=w.node_tree.nodes['Background'];b.inputs[0].default_value=lin('#e6e0ea');b.inputs[1].default_value=.31
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.clip_end=300;cam=bpy.data.objects.new('c',c);cam.rotation_euler=(math.pi/3,0,math.pi/4);S.collection.objects.link(cam);S.camera=cam
    R=S.render;R.engine='CYCLES';R.film_transparent=True;R.use_persistent_data=True;S.view_settings.view_transform='Standard';R.image_settings.file_format='PNG';R.image_settings.color_mode='RGBA';R.image_settings.compression=30
    C=S.cycles;kit.device();C.sample_clamp_indirect=4;C.pixel_filter_type='BLACKMAN_HARRIS';C.filter_width=1.1;C.adaptive_threshold=.03
    m=bpy.data.meshes.new('floor');m.from_pydata([(-40,-40,0),(40,-40,0),(40,40,0),(-40,40,0)],[],[(0,1,2,3)]);floor=bpy.data.objects.new('floor',m);S.collection.objects.link(floor);floor.is_shadow_catcher=True
    white=bpy.data.materials.new('mask');white.use_nodes=True;n=white.node_tree.nodes['Principled BSDF'];n.inputs['Emission Color'].default_value=(1,1,1,1);n.inputs['Emission Strength'].default_value=1
    def points(o,dg):
        e=o.evaluated_get(dg);h=e.to_mesh();v=np.empty(len(h.vertices)*3,np.float32);h.vertices.foreach_get('co',v);e.to_mesh_clear();M=np.array(e.matrix_world);return v.reshape(-1,3)@M[:3,:3].T+M[:3,3]
    def between(it,v):
        """True when this part stands between us and a guest on the nearest tile."""
        a,b=v.min(0),v.max(0);m=(a+b)/2
        # Seen from behind, a low back hides the hips too. Seen from the front, a rail under the cushion hides nothing.
        if b[2]<max(piece['height']*TILE,.3)+(.09 if it.near==1 and not it.away or it.rot==2 else -.12):return False
        w,d=(fp[1],fp[0]) if it.rot%4==2 else fp;long=lambda i:b[i]-a[i]>1.3
        dx=0 if long(0) else m[0]-min(max(round(float(m[0])),0),w-1);dy=0 if long(1) else m[1]+min(max(round(float(-m[1])),0),d-1);tile=lambda i,q:0 if abs(q)<.15 and b[i]-a[i]>.7 else q
        return (tile(0,dx)-tile(1,dy))/math.sqrt(2)>.2
    made={'dots':dots,'samples':samples,'at':{},'glow':{},'size':None};alpha=lambda f:_alpha(f)
    def _alpha(f):
        i=bpy.data.images.load(f);W,Hh=i.size;a=np.empty(W*Hh*4,np.float32);i.pixels.foreach_get(a);bpy.data.images.remove(i);return a.reshape(Hh,W,4)[::-1,:,3]*255
    for state in states:
        for rot in turns:
            for o in [o for i in Item.all for o in i.objs]:bpy.data.objects.remove(o,do_unlink=True)
            for kind in(bpy.data.meshes,bpy.data.curves):
                for q in [q for q in kind if not q.users]:kind.remove(q)
            Item.all.clear();kit.R.seed(7);it=Item(piece['id'],0,0,rot,fp);it.near=1 if rot in(4,6) else -1;it.away=rot in(0,6);it.glow=[];it.never=set();D.make(state)
            floor.hide_render=False;dg=bpy.context.evaluated_depsgraph_get();dg.update();V={o:points(o,dg) for o in it.objs};V={o:v for o,v in V.items() if len(v)}
            if not V:raise SystemExit('design.py made nothing: make(state) has to build at least one part')
            if seat:
                it.front|={o for o,v in V.items() if o not in it.never and between(it,v)};thin=[(V[o].min(0),V[o].max(0)) for o in it.front if o in V];thin=[(a,b) for a,b in thin if min(b-a)<.3]
                it.front|={o for o,v in V.items() if o not in it.front|it.never and any((v.min(0)>=a-.04).all() and (v.max(0)<=b+.04).all() for a,b in thin)}
                for o,p in it.__dict__.get('kin',{}).items():(it.front.add if p in it.front else it.front.discard)(o)
            A=np.concatenate(list(V.values()));x=A@np.array(cr)*P0;y=-(A@np.array(cu))*P0;box=[math.floor(x.min()),math.floor(y.min()),math.ceil(x.max()),math.ceil(y.max())];rig(max(box[2]-box[0],box[3]-box[1])/P0)
            if rot==4 and state==0:made['size']=[round(float(v),3) for v in (*A.min(0),*A.max(0))];made['points']=int(len(A))
            if seat and rot==4 and state==0:
                made['seats']=[]
                for i in range(fp[0]):
                    for j in range(fp[1]):
                        # from above the lap down, at the place where a guest really sits
                        hit=S.ray_cast(dg,Vector((i,-j-.05,piece['height']*TILE+.22)),Vector((0,0,-1)));made['seats'].append(round(hit[1].z,3) if hit[0] and hit[4].name!='floor' else None)
            def shot(tag,show,k,pad,spp,hold=(),ground=False,bounce=5,clean=True):
                p=pad if isinstance(pad,list) else [pad]*4;l,t,r,b=box[0]-p[0],box[1]-p[1],box[2]+p[2],box[3]+p[3];W,Hh=r-l,b-t;R.resolution_x=round(W*k);R.resolution_y=round(Hh*k);c.ortho_scale=max(W,Hh)/P0;cam.location=cr*((l+r)/2/P0)-cu*((t+b)/2/P0)+cd*100
                for o in it.objs:o.is_holdout=o in hold;o.visible_camera=o in show or o in hold
                for o,*_ in lights:o.hide_render=(o is top)!=ground
                C.samples=spp;C.max_bounces=bounce;C.use_denoising=clean;floor.hide_render=not ground;f=f'{rot}.{state}.{tag}.png';R.filepath=os.path.join(out,f);bpy.ops.render.render(write_still=True);return[f,l,t,k]
            s=set(it.objs);k={'0':shot('back',s,dots,3,samples)}
            if it.front:S.view_layers[0].material_override=white;k['1']=shot('front',it.front,dots,3,64,s-it.front,bounce=0,clean=False);S.view_layers[0].material_override=None
            far=round(60+1.6*(box[3]-box[1])+.3*(box[2]-box[0]));a=_alpha(os.path.join(out,shot('shadow',(),.25,far,16,(),True,1)[0]));yy,xx=np.nonzero(a>9)
            pad=[12]*4 if not len(xx) else [max(12,round(v)) for v in(far-xx.min()*4+12,far-yy.min()*4+12,far-(a.shape[1]-1-xx.max())*4+12,far-(a.shape[0]-1-yy.max())*4+12)]
            for _ in range(3):
                k['2']=shot('shadow',(),dots/2,pad,max(8,samples//2),(),True,1);a=_alpha(os.path.join(out,k['2'][0]))
                if max(np.percentile(e,80) for e in(a[0],a[-1],a[:,0],a[:,-1]))<=12:break
                pad=[round(v*1.3+15) for v in pad]
            made['at'][f'{rot}|{state}']=k;made['glow'][f'{rot}|{state}']=[[*[round(q*P0,1) for q in((it.m@Vector(g[:3])).dot(cr),-(it.m@Vector(g[:3])).dot(cu),g[3])],*g[4:]] for g in it.glow]
            say(f'  drawn: {dict(zip((4,2,0,6),("front","front, turned","back","back, turned")))[rot]}, state {state}')
    json.dump(made,open(os.path.join(out,'made.json'),'w'));return made
