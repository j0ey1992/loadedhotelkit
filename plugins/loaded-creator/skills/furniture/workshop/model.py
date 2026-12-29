"""Turns a piece from design.py into one light .glb for rooms and games. Called by loaded.py model; makers do not change this file.
The materials of kit.py are worked out by Blender while it draws, so a .glb cannot carry them: they are painted here into three pictures (colour with its creases, shine and metal, glow)."""
import sys,os,math,importlib.util
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
import bpy
import numpy as np
UP=.8165
def make(folder,piece,to,state=0,faces=12000):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    import kit;from kit import Item
    kit.M.clear();Item.all.clear();kit.R.seed(7);sys.path.insert(0,folder)
    sp=importlib.util.spec_from_file_location('design',os.path.join(folder,'design.py'));D=importlib.util.module_from_spec(sp);sp.loader.exec_module(D)
    w,d=piece['tiles'];it=Item(piece['id'],0,0,4,(w,d));it.near=1;it.away=False;it.glow=[];it.never=set();D.make(state);S=bpy.context.scene;view=bpy.context.view_layer
    view.update();dg=bpy.context.evaluated_depsgraph_get();O=[];count=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
    for o in it.objs:
        m=bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        if not m.polygons:continue
        m.transform(o.matrix_world)
        if o.matrix_world.determinant()<0:m.flip_normals()
        if not m.materials:m.materials.append(kit.mat('plain'))
        n=bpy.data.objects.new('p',m);S.collection.objects.link(n);O.append(n)
    for o in list(it.objs):bpy.data.objects.remove(o,do_unlink=True)
    if not O:raise SystemExit('design.py made nothing: make(state) has to build at least one part')
    # Which layer a part is in: what rises above the lap behind, left or right of a guest is drawn by itself.
    lap=piece['height']*UP;G={}
    for o in O:
        q=np.array([v.co[:] for v in o.data.vertices]);a,b=q.min(0),q.max(0);x=(a[0]+b[0])/2;y=(a[1]+b[1])/2;g='Body'
        if piece.get('seat') and b[2]>lap+.06:
            if y>-(d-1)+.2:g='LS_SeatBack'
            elif x<-.22 and b[0]-a[0]<.6:g='LS_SeatLeft'
            elif x>w-1+.22 and b[0]-a[0]<.6:g='LS_SeatRight'
        G.setdefault(g,[]).append(o)
    k=faces/max(1,sum(map(count,O)))
    for o in O:
        t=count(o);view.objects.active=o
        if k<1 and t>60:x=o.modifiers.new('d','DECIMATE');x.ratio=min(1,max(40/t,k));bpy.ops.object.modifier_apply(modifier='d')
        o.data.shade_smooth();o.data.set_sharp_from_angle(angle=.75)
        while o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UVMap')
    def pick(L):
        bpy.ops.object.select_all(action='DESELECT')
        for o in L:o.select_set(True)
        view.objects.active=L[0]
    P=[]
    for g,L in G.items():  # joined first: painting goes through every object by itself, and a hundred small ones take for ever
        pick(L)
        if len(L)>1:bpy.ops.object.join()
        L[0].name=g;P.append(L[0])
    pick(P);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.002);bpy.ops.object.mode_set(mode='OBJECT')
    S.render.engine='CYCLES';kit.device();S.cycles.samples=12;S.cycles.use_denoising=False;mats={m for o in P for m in o.data.materials if m};part=lambda m,t:next(x for x in m.node_tree.nodes if x.type==t)
    def paint(kind,size,plain=False):
        img=bpy.data.images.new(piece['id']+'-'+kind,size,size)
        if plain:img.colorspace_settings.name='Non-Color'
        undo=[]
        for m in mats:
            N=m.node_tree.nodes;l=m.node_tree.links;out=part(m,'OUTPUT_MATERIAL');b=part(m,'BSDF_PRINCIPLED');e=N.new('ShaderNodeEmission');t=N.new('ShaderNodeTexImage');t.image=img;N.active=t;new=[e,t]
            def src(s,to):
                if b.inputs[s].is_linked:l.new(b.inputs[s].links[0].from_socket,to)
                else:to.default_value=b.inputs[s].default_value
            if kind=='colour':  # the soft dark where parts meet travels in the colour: the game has no light that finds it
                x=N.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs['Factor'].default_value=1;src('Base Color',x.inputs['A']);a=N.new('ShaderNodeAmbientOcclusion');a.samples=8;a.inputs['Distance'].default_value=.4;r=N.new('ShaderNodeMapRange');r.inputs[1].default_value=.15;r.inputs[3].default_value=.5
                l.new(a.outputs['AO'],r.inputs[0]);l.new(r.outputs[0],x.inputs['B']);l.new(x.outputs['Result'],e.inputs[0]);new+=[x,a,r]
            elif kind=='shine':c=N.new('ShaderNodeCombineColor');src('Roughness',c.inputs[1]);src('Metallic',c.inputs[2]);l.new(c.outputs[0],e.inputs[0]);new.append(c)
            else:src('Emission Color',e.inputs[0]);e.inputs[1].default_value=min(1,b.inputs['Emission Strength'].default_value)
            old=out.inputs[0].links[0].from_socket;l.new(e.outputs[0],out.inputs[0]);undo.append((m,old,out,new))
        bpy.ops.object.bake(type='EMIT',margin=4,use_clear=True)
        for m,old,out,new in undo:
            m.node_tree.links.new(old,out.inputs[0])
            for x in new:m.node_tree.nodes.remove(x)
        img.pack();return img
    lit=any(part(m,'BSDF_PRINCIPLED').inputs['Emission Strength'].default_value>0 for m in mats);pics=[paint('colour',1024),paint('shine',512,True)]+([paint('glow',512)] if lit else [])
    def final(name,alpha=1):
        F=bpy.data.materials.new(name);F.use_nodes=True;N=F.node_tree.nodes;l=F.node_tree.links;b=N['Principled BSDF']
        def tex(i):t=N.new('ShaderNodeTexImage');t.image=i;return t.outputs[0]
        l.new(tex(pics[0]),b.inputs['Base Color']);s=N.new('ShaderNodeSeparateColor');l.new(tex(pics[1]),s.inputs[0]);l.new(s.outputs[1],b.inputs['Roughness']);l.new(s.outputs[2],b.inputs['Metallic'])
        if lit:l.new(tex(pics[2]),b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1.3
        if alpha<1:b.inputs['Alpha'].default_value=alpha
        return F
    # An alpha that Blender works out while it draws (water that is clear from our side) becomes a light tint.
    see=lambda m:(lambda k:.12 if k.is_linked else round(k.default_value,2))(part(m,'BSDF_PRINCIPLED').inputs['Alpha'])
    F={}
    for o in P:
        # glass keeps being glass: one more material for every degree of it
        kinds=[see(m) if m else 1 for m in o.data.materials];index=[p.material_index for p in o.data.polygons];own=sorted(set(kinds),reverse=True);o.data.materials.clear()
        for a in own:o.data.materials.append(F.get(a) or F.setdefault(a,final(piece['id'] if a==1 else f"{piece['id']}-{a}",a)))
        for p,i in zip(o.data.polygons,index):p.material_index=own.index(kinds[min(i,len(kinds)-1)])
        while o.data.color_attributes:o.data.color_attributes.remove(o.data.color_attributes[0])
    A=np.concatenate([np.array([v.co[:] for v in o.data.vertices]) for o in P]);size=A.max(0)-A.min(0);fit=min(1,w/size[0],d/size[1]);pick(P)
    bpy.ops.export_scene.gltf(filepath=to,export_format='GLB',use_selection=True,export_apply=True,export_animations=False,export_skins=False,export_cameras=False,export_lights=False,export_image_format='JPEG',export_image_quality=88)
    e=dict(id=piece['id']+'-1',name=piece['title'],kind='model',model=piece['id'],x=0,y=0,rot=4,width=w,depth=d,height=round(max(.1,float(size[2])*fit/UP),3),solid=True)
    if piece.get('seat'):e['seatHeight']=round(piece['height']*fit,3)
    return e,sum(map(count,P))
