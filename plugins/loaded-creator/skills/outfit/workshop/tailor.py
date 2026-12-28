"""The tailor's table: the hotel's real 3D characters, cloth cut from their own shape, and joints that make it move with them.

A design is outfits/<name>/design.py with  def make(k): ...  Everything is in the character's own rest pose, in metres:
x is forward, y is to his left, z is up. He is 1.2 high. k.zones() prints where everything is.

  form=k.form(out=.014)                     one smooth skin around the body, `out` away from it: the cloth to cut from
  shirt=k.cut(form,lambda p,z,t:z in('chest','belly') or z=='upperarm' and t<.7, mat, thick=.008)
                                            keeps the part where the test is true. z is the zone, t runs 0 to 1 along it
  k.skirt(form,z1,z0,mat,flare=.4)          a skirt or the tails of a coat, from z1 down to z0, all round both legs. Cloth cut from
                                            the form below the hips splits like trousers, so use this. open=.5 leaves it open in front,
                                            waves=(7,.1) gives folds, thick= and out= as in cut. Hem, seams and buttons work on it too
  k.hem(shirt,mat,r=.008,where=lambda p:..) a rolled edge along the open sides
  k.seam(shirt,[(x,y,z),(x,y,z)],mat)       a stitched line or piping that follows the cloth: pockets, panels, stripes (r=thickness)
  k.patch(shirt,(x,y,z),(w,h),mat)          a flap, pocket or badge that bends with the cloth
  k.on(shirt,(x,y,z))                       the point on the cloth nearest to a place, and the way it faces: for buttons and badges
  k.front(shirt,y,z) and k.back(shirt,y,z)  the same, straight from the front or from behind: for rows, panels and anything in the middle
  k.ball/k.disc/k.box/k.tube(...)           small parts; bone='Head' keeps a hard part on one joint, otherwise it bends with the cloth
  k.add(obj,bone=None)                      your own Blender mesh
For a character of your own (slot "body") there is no Lion under it. You shape the whole figure round the same joints:
  body=k.flesh([('limb',[(x,y,z,r),...]),('ball',(x,y,z),(rx,ry,rz))],mat,paint=lambda p,z,t: other_mat or None)
                                            shapes melt together into one skin; what is not in the middle is made on both sides
  k.flesh([...],mat,bone='Head')            a head, a tail end or a wing that stays hard on one joint
  k.eye((x,y,z),r,'#ffb21e',lid=mat)        a living eye: ball, iris, pupil, light; `lid` .0 wide open to .6 sleepy, `tilt` gives a mood
  k.scales(body,lambda p,z,t:...,(w,h),mat) rows of feathers, scales or plates that lie on the skin
  k.form(parts=[body]) and k.cut(...)       clothes cut from your own figure
  k.mat('#7a1f35',rough=.8,cloth=.4)        colours; picture='file.png' for a print, metal=1 for brass
"""
import bpy,bmesh,json,os,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
BONES={'pelvis':('Hips','Spine'),'belly':('Spine','Spine2'),'chest':('Spine2','Neck'),'neck':('Neck','Head'),'head':('Head',None),
 'shoulder':('RightShoulder','RightArm'),'upperarm':('RightArm','RightForeArm'),'forearm':('RightForeArm','RightHand'),'hand':('RightHand',None),
 'thigh':('RightUpLeg','RightLeg'),'shin':('RightLeg','RightFoot'),'foot':('RightFoot','RightToeBase')}
SKIN=('Torso','Upper arms','Forearms','Legs','Neck','Hands','Paws','Ankles')
FORM=('Torso','Upper arms','Forearms','Legs','Neck','Palm shorts')
def lin(h):
    h=h.lstrip('#');f=lambda c:c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4;return tuple(f(int(h[i:i+2],16)/255) for i in(0,2,4))
class Tailor:
    def __init__(k,arm,body):
        k.arm=arm;k.body=body;k.made=[];k.hard={};k.whole=False;k.solid=True;k.at={b.name.replace('mixamorig',''):b.head_local.copy() for b in arm.data.bones};k.n=0
        k.lines={}
        for z,(a,b) in BONES.items():
            s=k.at[a];e=k.at[b] if b else s+(Vector((0,0,.2)) if z=='head' else (k.at[a]-k.at['RightForeArm']).normalized()*.1);k.lines[z]=(s,e)
    def zones(k):
        for z,(a,b) in k.lines.items():print(f'  {z:9} from {tuple(round(v,3) for v in a)} to {tuple(round(v,3) for v in b)}   (right side; the left is the same with y the other way)')
    def zone(k,p,arm=None):
        """The zone of a point and how far along it, 0 at the body end."""
        q=Vector((p.x,-abs(p.y),p.z));best=None;arm=None if k.solid else k._onarm(p) if arm is None else bool(arm)
        for z,(a,b) in k.lines.items():
            if arm is not None and arm!=(z in('upperarm','forearm','hand')):continue
            d=b-a;t=max(0,min(1,(q-a).dot(d)/d.length_squared));m=(q-(a+d*t)).length-{'chest':.09,'belly':.09,'pelvis':.08,'thigh':.05,'upperarm':.045,'head':.1}.get(z,.03)
            if best is None or m<best[0]:best=(m,z,t)
        return best[1],best[2]
    def _onarm(k,p):
        """Whether this place lies on an arm. The slim ones hold their arms close, so the nearest skin says it better than a distance."""
        if not getattr(k,'_skin',None):
            V=[];P=[];k._arms=[]
            for n in('Torso','Neck','Palm shorts','Legs','Face','Upper arms','Forearms','Hands'):
                o=k.body.get(n)
                if o:b=len(V);V+=[v.co.copy() for v in o.data.vertices];P+=[tuple(b+i for i in f.vertices) for f in o.data.polygons];k._arms+=[n in('Upper arms','Forearms','Hands')]*len(o.data.polygons)
            k._skin=BVHTree.FromPolygons(V,P)
        i=k._skin.find_nearest(p)[2];return False if i is None else k._arms[i]
    def mat(k,colour,rough=.75,metal=0,cloth=0,shine=0,picture=None,glow=0):
        m=bpy.data.materials.new('cloth');m.use_nodes=True;n=m.node_tree.nodes['Principled BSDF'];n.inputs['Base Color'].default_value=(*lin(colour),1);n.inputs['Roughness'].default_value=rough;n.inputs['Metallic'].default_value=metal
        n.inputs['Sheen Weight'].default_value=cloth*.12;n.inputs['Sheen Roughness'].default_value=.4;n.inputs['Coat Weight'].default_value=shine;m.use_backface_culling=False
        if glow:n.inputs['Emission Color'].default_value=(*lin(colour),1);n.inputs['Emission Strength'].default_value=glow
        if picture:
            i=m.node_tree.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(os.path.join(k.folder,picture));m.node_tree.links.new(i.outputs['Color'],n.inputs['Base Color'])
        return m
    def _obj(k,me,name,mat):
        k.n+=1;o=bpy.data.objects.new(f'{name} {k.n}',me);bpy.context.scene.collection.objects.link(o)
        if mat is not None:me.materials.clear();me.materials.append(mat)
        for f in me.polygons:f.use_smooth=True
        return o
    def _apply(k,o):
        dg=bpy.context.evaluated_depsgraph_get();dg.update();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));old=o.data;o.modifiers.clear();o.data=me
        if not old.users:bpy.data.meshes.remove(old)
        return o
    def _cap(k,t):
        """Closes every opening of a skin (neck, wrists, ankles) with a fan of triangles from its middle."""
        left={e for e in t.edges if e.is_boundary}
        while left:
            e=left.pop();loop=[e];
            for q in loop:
                for v in q.verts:
                    for n in v.link_edges:
                        if n in left:left.remove(n);loop.append(n)
            vs={v for q in loop for v in q.verts};c=t.verts.new(sum((v.co for v in vs),Vector())/len(vs))
            for q in loop:
                x,y=q.verts;l=q.link_loops[0]
                if l.vert is x:x,y=y,x
                try:t.faces.new((x,y,c))
                except ValueError:pass
    def form(k,out=.014,fine=.0085,smooth=12,parts=FORM):
        if not k.solid and parts is FORM:
            # The slim ones hold their arms against the waist. Sleeves are made apart and set in at the shoulder, so they never grow onto the body.
            two=[k._form(out,fine,smooth,[n for n in FORM if ('arm' in n)==a],a) for a in(False,True)];bm=bmesh.new()
            for a,o in enumerate(two):
                l=bm.verts.layers.int.get('arm') or bm.verts.layers.int.new('arm');n=len(bm.verts);bm.from_mesh(o.data);bm.verts.ensure_lookup_table()
                for v in bm.verts[n:]:v[l]=a
                bpy.data.objects.remove(o,do_unlink=True)
            me=bpy.data.meshes.new('form');bm.to_mesh(me);bm.free();o=k._obj(me,'form',None);o.hide_render=True;return o
        return k._form(out,fine,smooth,parts)
    def _form(k,out,fine,smooth,parts,sleeves=False):
        bm=bmesh.new()
        named=[k.body[n] for n in parts if isinstance(n,str) and n in k.body];rest=[n for n in parts if not isinstance(n,str)]
        # the Lion's parts are solids; those of the others are pieces of one open skin: sew them together and close it first
        for group in([[o] for o in named] if k.solid else [named] if named else [])+[[o] for o in rest]:
            t=bmesh.new()
            for o in group:t.from_mesh(o.data)
            bmesh.ops.remove_doubles(t,verts=t.verts,dist=.0004)
            if len(group)>1 or not k.solid and group[0] in named:k._cap(t)  # one piece of that skin alone is open too
            t.normal_update()
            for v in t.verts:v.co+=v.normal*out
            m=bpy.data.meshes.new('t');t.to_mesh(m);t.free();bm.from_mesh(m);bpy.data.meshes.remove(m)
        if sleeves:
            for side in('Right','Left'):  # the round of the shoulder, so the sleeve reaches well into the body
                c=k.at[side+'Arm'];R=min((v.co-c).length for v in k.body['Upper arms'].data.vertices if v.co.z<c.z-.02)+.004;t=bmesh.new();bmesh.ops.create_uvsphere(t,u_segments=20,v_segments=12,radius=max(.03,R)+out);bmesh.ops.translate(t,vec=c+Vector((0,-.012 if c.y>0 else .012,-.004)),verts=t.verts);m=bpy.data.meshes.new('t');t.to_mesh(m);t.free();bm.from_mesh(m);bpy.data.meshes.remove(m)
        me=bpy.data.meshes.new('form');bm.to_mesh(me);bm.free();o=k._obj(me,'form',None);r=o.modifiers.new('r','REMESH');r.mode='VOXEL';r.voxel_size=fine;s=o.modifiers.new('s','SMOOTH');s.factor=.5;s.iterations=smooth;k._apply(o)
        for f in o.data.polygons:f.use_smooth=True
        o.hide_render=True;return o
    def cut(k,form,keep,mat,thick=.008,flare=None,name='cloth',edge=3,folds=.0045):
        """`flare(p,z,t)` gives a Vector to move a point by: a wider hem, folds, a collar that stands up."""
        bm=bmesh.new();bm.from_mesh(form.data);l=bm.verts.layers.int.get('arm');zone=lambda v:k.zone(v.co,v[l]) if l else k.zone(v.co);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not keep(v.co,*zone(v))],context='VERTS');bm.verts.ensure_lookup_table()
        seen=set();groups=[]
        for v in bm.verts:   # crumbs that are left over are not cloth
            if v in seen:continue
            g=[v];seen.add(v)
            for x in g:
                for e in x.link_edges:
                    w=e.other_vert(x)
                    if w not in seen:seen.add(w);g.append(w)
            groups.append(g)
        big=max(map(len,groups),default=0);bmesh.ops.delete(bm,geom=[v for g in groups if len(g)<big*.06 for v in g],context='VERTS')
        for _ in range(edge*4):  # a straight, clean edge instead of a stair
            rim=[v for v in bm.verts if v.is_boundary];new={v:sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),Vector())/max(1,sum(e.is_boundary for e in v.link_edges)) for v in rim}
            for v,c in new.items():v.co=v.co.lerp(c,.6)
        if flare:
            for v in bm.verts:
                d=flare(v.co.copy(),*zone(v))
                if d is not None:v.co+=Vector(d)
        if folds:
            # cloth gathers where he bends: elbows, armpits, the waist and the knees
            bm.normal_update();spots=[(k.at['RightForeArm'],.075,95,'RightArm'),(k.at['RightArm'],.07,80,'RightForeArm'),(k.at['RightLeg'],.08,90,'RightUpLeg'),(Vector((0,0,k.at['Spine'].z+.065)),.075,85,None)];push=[]
            for v in bm.verts:
                q=Vector((v.co.x,-abs(v.co.y),v.co.z));d=0
                for c,w,f,to in spots:
                    if to:ax=(k.at[to]-c).normalized();u=(q-c).dot(ax);far=(q-c-ax*u).length;g=math.exp(-(u/w)**2)*(far<.14)
                    else:u=q.z-c.z;g=math.exp(-(u/w)**2)*(abs(q.y)<.2)
                    turn=math.atan2(q.x-c.x,q.y-c.y);x=math.sin(f*u+2.1*math.sin(turn*2+v.co.y*9)+turn*1.3);d+=g*(1-abs(x))**1.6*(.55+.45*math.sin(turn*3+u*20))
                push.append((v,v.normal*(-d*folds*1.5)))
            for v,d in push:v.co+=d
        me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=k._obj(me,name,mat);o['rim']=1
        if not len(me.polygons):raise SystemExit(f'{name}: nothing was left after the cut. Print k.zones() and look at the test again')
        k.sheet=getattr(k,'sheet',{});k.sheet[o.name]=me.copy()
        s=o.modifiers.new('t','SOLIDIFY');s.thickness=thick;s.offset=1;s.use_rim=True;k._apply(o)
        for f in o.data.polygons:f.use_smooth=True
        k.made.append(o);return o
    def _hangs(k,cloth,f):
        """What is sewn to a skirt moves with it, also where a hand hangs beside it."""
        n=len(k.made);got=f();q=getattr(k,'falls',{}).get(cloth.name)
        for o in k.made[n:]:o['on']=cloth.name
        if q:
            for o in k.made[n:]:k.falls[o.name]=q
        return got
    def hem(k,cloth,*a,**b):return k._hangs(cloth,lambda:k._hem(cloth,*a,**b))
    def seam(k,cloth,*a,**b):return k._hangs(cloth,lambda:k._seam(cloth,*a,**b))
    def patch(k,cloth,*a,**b):return k._hangs(cloth,lambda:k._patch(cloth,*a,**b))
    def skirt(k,form,z1,z0,mat,flare=.4,open=0,waves=None,thick=.008,out=.002,name='skirt',steps=96,rows=16):
        V=[];P=[]
        for n in('Torso','Palm shorts','Legs','Belt'):  # his trunk and legs, never the arms that hang beside them
            q=k.body.get(n)
            if q:b=len(V);V+=[v.co for v in q.data.vertices];P+=[tuple(b+i for i in f.vertices) for f in q.data.polygons]
        t=BVHTree.FromPolygons(V,P);far=sorted(t.find_nearest(v.co)[3] for v in form.data.vertices if abs(v.co.z-z1)<.05 and abs(v.co.y)<.1);out+=far[len(far)//2] if far else .015;cx=sum(v.co.x for v in form.data.vertices if abs(v.co.z-z1)<.02)/max(1,sum(abs(v.co.z-z1)<.02 for v in form.data.vertices))
        def reach(a,z):  # how far the body comes out in this direction
            d=Vector((math.cos(a),math.sin(a),0));h=t.ray_cast(Vector((cx,0,z))+d*.6,-d,.6);return .6-h[3] if h[0] is not None else 0
        bm=bmesh.new();grid=[]
        for r in range(rows+1):
            u=r/rows;z=z1+(z0-z1)*u;g=open*u**1.3/2;row=[]
            for i in range(steps+(1 if open else 0)):
                a=(g+(2*math.pi-2*g)*i/steps) if open else 2*math.pi*i/steps;R=reach(a,z1)+out+(z1-z)*flare
                if waves:R+=waves[1]*(z1-z)*math.sin(a*waves[0])
                R=max(R,max(reach(a,z),reach(a,min(z1,z+.02)))*.97+out);row.append(bm.verts.new((cx+R*math.cos(a),R*math.sin(a),z)))
            grid.append(row)
        n=len(grid[0])
        for a,b in zip(grid,grid[1:]):
            for i in range(n-1 if open else n):j=(i+1)%n;bm.faces.new((a[i],b[i],b[j],a[j]))
        bm.normal_update();me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=k._obj(me,name,mat);o['rim']=1;k.sheet=getattr(k,'sheet',{});k.sheet[o.name]=me.copy()
        s=o.modifiers.new('t','SOLIDIFY');s.thickness=thick;s.offset=1;s.use_rim=True;k._apply(o)
        for f in o.data.polygons:f.use_smooth=True
        st=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))));hip=k.at['RightUpLeg'].z
        def weights(p):  # the hips carry it at the top, further down it goes with the legs, evenly in the middle
            g=.94*st(hip+.045,hip-.045,p.z);s=st(-.07,.07,p.y);return {'mixamorigHips':1-g,'mixamorigLeftUpLeg':g*s,'mixamorigRightUpLeg':g*(1-s)}
        k.falls=getattr(k,'falls',{});k.falls[o.name]=(z1,weights);k.made.append(o);return o
    def _hem(k,cloth,mat,r=.007,where=None,sides=8,out=.004):
        me=k.sheet[cloth.name];bm=bmesh.new();bm.from_mesh(me);bm.normal_update();edges=[e for e in bm.edges if e.is_boundary and(not where or where((e.verts[0].co+e.verts[1].co)/2))];left=set(edges);made=[]
        while left:
            e=left.pop();run=list(e.verts)
            for end in(0,1):
                while True:
                    v=run[-1] if end else run[0];n=next((x for x in v.link_edges if x in left),None)
                    if not n:break
                    left.discard(n);w=n.other_vert(v);run.append(w) if end else run.insert(0,w)
            if len(run)<6:continue
            closed=run[0]==run[-1];pts=[v.co+v.normal*(r*.3+out) for v in(run[:-1] if closed else run)]
            for _ in range(3):pts=[(pts[i-1]+pts[i]*2+pts[(i+1)%len(pts)])/4 if closed or 0<i<len(pts)-1 else pts[i] for i in range(len(pts))]
            made.append(k.tube(pts[::2] if len(pts)>16 else pts,r,mat,closed=closed,sides=sides))
        bm.free();return made
    def tube(k,pts,r,mat,closed=False,sides=8,bone=None,flat=1):
        c=bpy.data.curves.new('tube','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=max(1,sides//4);c.use_fill_caps=True;c.resolution_u=2;s=c.splines.new('NURBS' if False else 'POLY');s.points.add(len(pts)-1);s.use_cyclic_u=closed
        for p,q in zip(s.points,pts):p.co=(*q,1)
        o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);dg=bpy.context.evaluated_depsgraph_get();me=bpy.data.meshes.new_from_object(o.evaluated_get(dg));bpy.data.objects.remove(o,do_unlink=True);return k.add(k._obj(me,'tube',mat),bone)
    def _seam(k,cloth,pts,mat,r=.0026,out=.001,closed=False,step=.012):
        pts=[Vector(p) for p in pts];full=[]
        for a,b in zip(pts,pts[1:]+(pts[:1] if closed else [])):
            n=max(1,round((b-a).length/step));full+=[a.lerp(b,i/n) for i in range(n)]
        if not closed:full.append(pts[-1])
        q=[k.on(cloth,p) for p in full];line=[c+d*out for c,d in q]
        for _ in range(2):line=[(line[i-1]+line[i]*2+line[(i+1)%len(line)])/4 if closed or 0<i<len(line)-1 else line[i] for i in range(len(line))]
        return k.tube(line,r,mat,closed=closed,sides=6)
    def _patch(k,cloth,p,size,mat,thick=.006,turn=0,round=.3,bend=None):
        c,d=k.on(cloth,p);up=Vector((0,0,1));side=up.cross(d).normalized();up=d.cross(side);w,h=size;n=10;bm=bmesh.new();rows=[]
        for j in range(n+1):
            row=[]
            for i in range(n+1):
                u,v=i/n*2-1,j/n*2-1;m=max(abs(u),abs(v));l=math.hypot(u,v) or 1;e=1-(1-m/l)*round*m;x,y=u*e*w/2,v*e*h/2;x,y=x*math.cos(turn)-y*math.sin(turn),x*math.sin(turn)+y*math.cos(turn)
                q,dd=k.on(cloth,c+side*x+up*y);row.append(bm.verts.new(q+dd*(.001+(thick if m<1 else thick*.35))))
            rows.append(row)
        for a,b in zip(rows,rows[1:]):
            for i in range(n):bm.faces.new((a[i],a[i+1],b[i+1],b[i]))
        me=bpy.data.meshes.new('patch');bm.to_mesh(me);bm.free();o=k._obj(me,'patch',mat);s=o.modifiers.new('t','SOLIDIFY');s.thickness=thick;s.offset=-1;k._apply(o)
        for f in o.data.polygons:f.use_smooth=True
        return k.add(o)
    def shade(k):
        """Soft dark in folds, under flaps and around buttons, kept in the points of the cloth, so the game shows it too."""
        V=[];P=[]
        for o in k.made:b=len(V);V+=[v.co for v in o.data.vertices];P+=[tuple(b+i for i in f.vertices) for f in o.data.polygons]
        for n in(() if k.whole else('Torso','Neck','Palm shorts','Crown','Nape')):
            o=k.body.get(n)
            if o:b=len(V);V+=[v.co for v in o.data.vertices];P+=[tuple(b+i for i in f.vertices) for f in o.data.polygons]
        t=BVHTree.FromPolygons(V,P);rays=[]
        for i in range(22):z=1-(i+.5)/22;a=i*2.39996;rays.append(Vector((math.sqrt(1-z*z)*math.cos(a),math.sqrt(1-z*z)*math.sin(a),z)))
        for o in k.made:
            me=o.data;v=[]
            for p in me.vertices:
                q=p.normal.to_track_quat('Z','Y');s=0
                for d in rays:
                    h=t.ray_cast(p.co+p.normal*.0012,q@d,.075)[3]
                    if h is not None:s+=(1-h/.075)*(.4+.6*d.z)
                v.append(max(.34,1-1.75*s/22))
            links=[[] for _ in v]
            for e in me.edges:a,b=e.vertices;links[a].append(b);links[b].append(a)
            v=[(x*2+sum(v[j] for j in l))/(2+len(l)) for x,l in zip(v,links)];c=me.color_attributes.new('Shade','FLOAT_COLOR','POINT');me.color_attributes.active_color=c
            for i,x in enumerate(v):c.data[i].color=(x,x*.985+.0,x*.98,1)
        for m in {m for o in k.made for m in o.data.materials if m}:
            n=m.node_tree;b=n.nodes['Principled BSDF'];mix=n.nodes.new('ShaderNodeMix');mix.data_type='RGBA';mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='Shade';i=b.inputs['Base Color']
            if i.links:n.links.new(i.links[0].from_socket,mix.inputs[6])
            else:mix.inputs[6].default_value=i.default_value
            n.links.new(a.outputs[0],mix.inputs[7]);n.links.new(mix.outputs[2],i)
    def on(k,cloth,p,out=0):
        """(point, direction) of the cloth nearest to p."""
        t=BVHTree.FromObject(cloth,bpy.context.evaluated_depsgraph_get());c,n,*_=t.find_nearest(Vector(p));m=sum((Vector(q[0]) for q in k.lines.values() if False),Vector())
        axis=Vector((0,0,c.z)) if abs(c.y)<.16 else c;d=n if n.dot(c-axis)>=0 or n.dot(Vector((1,0,0)))>.2 else -n;return c+d*out,d
    def front(k,cloth,y,z,out=0,side=1):
        t=BVHTree.FromObject(cloth,bpy.context.evaluated_depsgraph_get());c,n,*_=t.ray_cast(Vector((side*.6,y,z)),Vector((-side,0,0)))
        if c is None:return k.on(cloth,(side*.2,y,z),out)
        n=n if n.x*side>0 else -n;return c+n*out,n
    def back(k,cloth,y,z,out=0):return k.front(cloth,y,z,out,-1)
    def _prim(k,make,p,d,mat,bone):
        bm=bmesh.new();make(bm);me=bpy.data.meshes.new('part');bm.to_mesh(me);bm.free();o=k._obj(me,'part',mat);q=Vector(d).to_track_quat('Z','Y') if d is not None else None;me.transform(Matrix.Translation(Vector(p))@(q.to_matrix().to_4x4() if q else Matrix()));return k.add(o,bone,one=True)
    def ball(k,p,r,mat,d=None,squash=1,bone=None):return k._prim(lambda b:(bmesh.ops.create_uvsphere(b,u_segments=14,v_segments=9,radius=r),bmesh.ops.scale(b,vec=(1,1,squash),verts=b.verts)),p,d,mat,bone)
    def disc(k,p,d,r,h,mat,bone=None,sides=24):
        def f(b):
            bmesh.ops.create_cone(b,cap_ends=True,segments=sides,radius1=r,radius2=r*.86,depth=h);bmesh.ops.bevel(b,geom=[e for e in b.edges if abs(e.verts[0].co.z-e.verts[1].co.z)<1e-6],offset=min(h,r)*.25,segments=2,affect='EDGES')
        return k._prim(f,p,d,mat,bone)
    def box(k,p,size,mat,d=None,bone=None,round=.25):
        def f(b):bmesh.ops.create_cube(b,size=1);bmesh.ops.scale(b,vec=size,verts=b.verts);bmesh.ops.bevel(b,geom=b.edges[:],offset=min(size)*round,segments=2,affect='EDGES')
        return k._prim(f,p,d,mat,bone)
    def add(k,o,bone=None,one=False):
        """bone: stays hard on that joint. one: a small part that moves as a whole with the cloth under it."""
        if bone and 'mixamorig'+bone not in k.arm.data.bones:raise SystemExit(f'There is no joint {bone}. Joints: '+', '.join(k.at))
        k.hard[o.name]=(bone,one);k.made.append(o);return o
    def fit(k):
        """Every point takes the joints of the body right under it, so cloth bends exactly where he bends."""
        own=[o for o in k.made if o.get('flesh')]
        for o in own:k._rig(o)
        src=[(o,o.data) for o in own] or [(o,o.data) for n,o in k.body.items() if n in SKIN];V=[];W=[];P=[]
        for o,me in src:
            names={g.index:g.name for g in o.vertex_groups};b=len(V);V+=[v.co.copy() for v in me.vertices];W+=[{names[g.group]:g.weight for g in v.groups if g.weight>.004} for v in me.vertices];me.calc_loop_triangles();P+=[tuple(b+i for i in t.vertices) for t in me.loop_triangles]
        tree=BVHTree.FromPolygons(V,P)
        side=[None,None]
        if not k.solid and not own:
            for a in(0,1):
                V2=[];Q=[];b=0;pick=[]
                for o,me in src:
                    n=len(me.vertices)
                    if ('arm' in o.name or o.name=='Hands')==bool(a):pick+=[(b,b+n)]
                    b+=n
                keep=[t for t in P if any(x<=t[0]<y for x,y in pick)];side[a]=(BVHTree.FromPolygons(V,keep),keep)
        def near(p,arm=None):
            t,faces=(tree,P) if arm is None or not side[arm] else side[arm]
            c,_,i,_=t.find_nearest(p);out={}
            if i is None:return {'mixamorigSpine2':1}
            for j in faces[i]:
                f=1/((V[j]-c).length+.002)
                for n,w in W[j].items():out[n]=out.get(n,0)+w*f
            return out
        # what lies on a skirt moves with the skirt, not with the leg under it
        hang=[(BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(f.vertices) for f in o.data.polygons]),*k.falls[o.name]) for o in k.made if o.name in getattr(k,'falls',{})];skin=near
        def near(p,arm=None):
            for t,top,f in hang:
                if p.z<top-.004 and k.zone(p,arm)[0] not in('upperarm','forearm','hand'):
                    h=t.find_nearest(p,.03)
                    if h[0] is not None:return f(p)
            return skin(p,arm)
        def flags(o):  # sleeve or body, as the cloth itself knows; what is sewn to a cloth asks that cloth
            me=o.data;q=me.attributes.get('arm')
            if q and len(q.data)==len(me.vertices):return [x.value for x in q.data]
            on=bpy.data.objects.get(o.get('on','')) if not k.solid else None;q=on and on.data.attributes.get('arm')
            if not q:return [None]*len(me.vertices)
            t=KDTree(len(on.data.vertices))
            for i,v in enumerate(on.data.vertices):t.insert(v.co,i)
            t.balance();return [q.data[t.find(v.co)[1]].value for v in me.vertices]
        for o in k.made:
            if o.get('flesh'):continue
            bone,one=k.hard.get(o.name,(None,False));me=o.data
            if bone:weights=[{'mixamorig'+bone:1}]*len(me.vertices)
            elif o.name in getattr(k,'falls',{}):weights=[k.falls[o.name][1](v.co) for v in me.vertices]
            elif one:weights=[near(sum((v.co for v in me.vertices),Vector())/len(me.vertices))]*len(me.vertices)
            else:
                weights=[near(v.co,a) for v,a in zip(me.vertices,flags(o))];links=[[] for _ in me.vertices]
                for e in me.edges:a,b=e.vertices;links[a].append(b);links[b].append(a)
                for _ in range(6):   # soft changes between joints, so sleeves do not crease
                    new=[]
                    for i,w in enumerate(weights):
                        w2=dict(w);s=sum(w.values()) or 1;w2={a:b/s for a,b in w2.items()}
                        for j in links[i]:
                            s=sum(weights[j].values()) or 1
                            for a,b in weights[j].items():w2[a]=w2.get(a,0)+b/s/max(1,len(links[i]))
                        new.append(w2)
                    weights=new
            groups={}
            for i,w in enumerate(weights):
                top=sorted(w.items(),key=lambda q:-q[1])[:4];s=sum(q[1] for q in top)
                for n,x in top:(groups.get(n) or groups.setdefault(n,o.vertex_groups.new(name=n))).add([i],x/s,'REPLACE')
            o.parent=k.arm;m=o.modifiers.new('Armature','ARMATURE');m.object=k.arm
    # ---- a whole figure of your own ----
    def flesh(k,shapes,mat,paint=None,bone=None,fine=.0075,melt=.014,mirror=True,name='flesh'):
        """`melt` is how softly the shapes run into each other. `paint(p,zone,t)` gives another material for a point, or None."""
        bm=bmesh.new()
        def ball(p,r,turn=None):
            t=bmesh.new();bmesh.ops.create_uvsphere(t,u_segments=28,v_segments=18,radius=1);M=Matrix.Translation(Vector(p))@((Matrix.Rotation(turn[2],4,'Z')@Matrix.Rotation(turn[1],4,'Y')@Matrix.Rotation(turn[0],4,'X')) if turn else Matrix())@Matrix.Diagonal((*[x+melt for x in r],1));bmesh.ops.transform(t,matrix=M,verts=t.verts);m=bpy.data.meshes.new('t');t.to_mesh(m);t.free();bm.from_mesh(m);bpy.data.meshes.remove(m)
        for q in shapes:
            sides=(1,-1) if mirror else (1,)
            if q[0]=='ball':
                p,r_=q[1],q[2];r_=(r_,)*3 if isinstance(r_,(int,float)) else r_;tn=q[3] if len(q)>3 else None
                for s in(sides if abs(p[1])>1e-4 else(1,)):ball((p[0],p[1]*s,p[2]),r_,(tn[0]*s,tn[1],tn[2]*s) if tn else None)
            else:
                pts=q[1]
                for s in(sides if any(abs(a[1])>1e-4 for a in pts) else(1,)):
                    for a,b in zip(pts,pts[1:]):
                        d=(Vector(b[:3])-Vector(a[:3])).length;n=max(2,round(d/max(.004,min(a[3],b[3])*.35)))
                        for i in range(n+1):
                            f=i/n;x=[a[j]+(b[j]-a[j])*f for j in range(4)];ball((x[0],x[1]*s,x[2]),(x[3],)*3)
        me=bpy.data.meshes.new(name);bm.to_mesh(me);bm.free();o=k._obj(me,name,None);m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=fine;m=o.modifiers.new('s','SMOOTH');m.factor=.5;m.iterations=10;k._apply(o)
        bm=bmesh.new();bm.from_mesh(o.data);bm.normal_update();move=[(v,v.normal*-melt*.8) for v in bm.verts]
        for v,d in move:v.co+=d
        for _ in range(3):bmesh.ops.smooth_vert(bm,verts=bm.verts,factor=.4,use_axis_x=True,use_axis_y=True,use_axis_z=True)
        bm.to_mesh(o.data);bm.free();me=o.data;me.materials.append(mat)
        if paint:
            at={}
            for f in me.polygons:
                m=paint(f.center.copy(),*k.zone(f.center))
                if m is not None:
                    if m.name not in at:me.materials.append(m);at[m.name]=len(me.materials)-1
                    f.material_index=at[m.name]
        m=o.modifiers.new('d','DECIMATE');m.ratio=max(.12,min(.5,9000/max(1,len(me.polygons)*2)));k._apply(o)
        for f in o.data.polygons:f.use_smooth=True
        if bone:return k.add(o,bone)
        o['flesh']=1;k.made.append(o);return o
    def _rig(k,o):
        a=k.at;S=[('Hips',a['Hips'],a['Spine'],.12),('Spine',a['Spine'],a['Spine1'],.12),('Spine1',a['Spine1'],a['Spine2'],.12),('Spine2',a['Spine2'],a['Neck'],.12),('Neck',a['Neck'],a['Head'],.05),('Head',a['Head'],a['Head']+Vector((0,0,.2)),.09)]
        for s in('Right','Left'):
            h=a[s+'Hand'];fa=a[s+'ForeArm'];t=a[s+'ToeBase'];f=a[s+'Foot']
            S+=[(s+'Shoulder',a[s+'Shoulder'],a[s+'Arm'],.03),(s+'Arm',a[s+'Arm'],fa,.045),(s+'ForeArm',fa,h,.04),(s+'Hand',h,h+(h-fa).normalized()*.12,.04),(s+'UpLeg',a[s+'UpLeg'],a[s+'Leg'],.055),(s+'Leg',a[s+'Leg'],f,.05),(s+'Foot',f,t,.035),(s+'ToeBase',t,t+Vector((.07,0,0)),.03)]
        T=[('Tail%d'%i,a['Tail%d'%i],a['Tail%d'%(i+1)],.03) for i in range(1,5)]+[('Tail5',a['Tail5'],a['Tail5']+(a['Tail5']-a['Tail4']),.03)]
        me=o.data;W=[]
        for v in me.vertices:
            p=v.co;w={}
            for n,x,y,r_ in S+(T if p.x<-.11 else []):
                d=y-x;t=max(0,min(1,(p-x).dot(d)/d.length_squared));q=max(0,(p-(x+d*t)).length-r_);w[n]=math.exp(-(q/.022)**2)+1e-9/(q+.01)
            m=max(w.values());W.append({'mixamorig'+n:x for n,x in w.items() if x>m*.03})
        links=[[] for _ in W]
        for e in me.edges:x,y=e.vertices;links[x].append(y);links[y].append(x)
        for _ in range(10):
            new=[]
            for i,w in enumerate(W):
                s=sum(w.values());w2={n:x/s for n,x in w.items()}
                for j in links[i]:
                    s=sum(W[j].values())
                    for n,x in W[j].items():w2[n]=w2.get(n,0)+x/s/len(links[i])
                new.append(w2)
            W=new
        g={}
        for i,w in enumerate(W):
            top=sorted(w.items(),key=lambda q:-q[1])[:4];s=sum(q[1] for q in top)
            for n,x in top:(g.get(n) or g.setdefault(n,o.vertex_groups.new(name=n))).add([i],x/s,'REPLACE')
        o.parent=k.arm;m=o.modifiers.new('Armature','ARMATURE');m.object=k.arm
    def eye(k,p,r,iris,white='#f7f2ea',lid=None,open=.15,tilt=0,look=(1,0,0),bone='Head',mirror=True):
        """One eye at p, and the other on the other side. The iris fills most of it, so it still reads in the room."""
        W=k.mat(white,rough=.18,shine=.8);I=k.mat(iris,rough=.15,shine=1);B=k.mat('#17110f',rough=.12,shine=1);G=k.mat('#ffffff',rough=.2,glow=1.2);out=[]
        def cap(c,d,rad,half,m,push):
            def f(b):
                bmesh.ops.create_uvsphere(b,u_segments=24,v_segments=24,radius=rad);bmesh.ops.delete(b,geom=[v for v in b.verts if v.co.z<rad*math.cos(half)-1e-5],context='VERTS')
            return k._prim(f,Vector(c)+Vector(d).normalized()*push,d,m,bone)
        for s in((1,-1) if mirror and abs(p[1])>1e-4 else(1,)):
            c=Vector((p[0],p[1]*s,p[2]));d=Vector((look[0],look[1]*s,look[2])).normalized()
            out+=[k.ball(c,r,W,bone=bone),cap(c,d,r*1.012,.82,I,0),cap(c,d,r*1.03,.46,B,0),k.ball(c+d*r*.93+Vector((0,.26*r,.36*r)),r*.17,G,bone=bone)]
            if lid is not None:
                n=(Vector((-.15,0,1))-d*(1-2*open)*.9+Vector((0,-s*tilt,0))).normalized();out.append(cap(c,n,r*1.10,1.45,lid,0))
        return out
    def scales(k,skin,where,size,mat,rows=None,lift=.004,point=.35,curl=.22,thick=.0035,mats=None):
        """Rows from the lowest up, each half a place further, every one lying on the skin and over the next."""
        me=skin.data;w,h=size;C=[(f.center.copy(),f.normal.copy()) for f in me.polygons];pick=[(c,n) for c,n in C if where(c,*k.zone(c))]
        if not pick:raise SystemExit('scales: no place passes the test')
        lo=min(c.z for c,_ in pick);hi=max(c.z for c,_ in pick);step=h*.52;t=BVHTree.FromObject(skin,bpy.context.evaluated_depsgraph_get());bm=bmesh.new();slot=[];count=0
        for row in range(int((hi-lo)/step)+2):
            z=lo+row*step;band=[c for c,_ in pick if abs(c.z-z)<step*.55];taken=[]
            for c in sorted(band,key=lambda c:(round(math.atan2(c.y-math.copysign(.2,c.y)*(abs(c.y)>.2),c.x)/.02)+(row%2)*3)):
                if any((c-q).length<w*.80 for q in taken):continue
                taken.append(c);p,n,*_=t.find_nearest(c)
                down=Vector((0,0,-1));down=(down-n*down.dot(n));
                if down.length<.2:continue
                down.normalize();side=n.cross(down);grid=[];N=5
                for j in range(N+1):
                    v=j/N;half=w/2*(math.sin(math.pi*min(1,.28+v*.55))**.7)*(1-max(0,v-.45)/.55*(.25+.75*point) if v>.45 else 1);line=[]
                    for i in range(5):
                        u=i/4*2-1;q=p+down*(v-.35)*h+side*u*half;base,nn,*_=t.find_nearest(q);line.append(bm.verts.new(base+nn*(lift+thick*(1-u*u)*1.6+curl*h*v*v*.35)))
                    grid.append(line)
                for a,b in zip(grid,grid[1:]):
                    for i in range(4):f=bm.faces.new((a[i],b[i],b[i+1],a[i+1]));f.smooth=True;slot.append(count%len(mats) if mats else 0)
                count+=1
        m=bpy.data.meshes.new('scales');bm.to_mesh(m);bm.free();o=k._obj(m,'scales',(mats or [mat])[0])
        for x in(mats or [])[1:]:m.materials.append(x)
        for f,i in zip(m.polygons,slot):f.material_index=i
        return k.add(o)
