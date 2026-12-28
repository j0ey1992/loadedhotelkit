"""A straw boater with a broad green ribbon and one brass pin, worn on the back of the head."""
from mathutils import Vector,Matrix
import math,bmesh,bpy
def make(k):
    straw=k.mat('#e6c987',rough=.85);edge=k.mat('#c79f55',rough=.85);green=k.mat('#1f5a45',rough=.6,cloth=.5);brass=k.mat('#e2a63a',rough=.25,metal=1)
    M=Matrix.Translation((-.050,0,1.150))@Matrix.Rotation(math.radians(-17),4,'Y')
    def turned(rows,mat,name):
        b=bmesh.new();rings=[[b.verts.new(M@Vector((r*1.04*math.cos(a*math.tau/56),r*math.sin(a*math.tau/56),z))) for a in range(56)] for r,z in rows]
        for u,v in zip(rings,rings[1:]):
            for i in range(56):b.faces.new((u[i],u[(i+1)%56],v[(i+1)%56],v[i]))
        for c in(rings[0],rings[-1]):
            if name!='brim':b.faces.new(c)
        bmesh.ops.recalc_face_normals(b,faces=b.faces);m=bpy.data.meshes.new(name);b.to_mesh(m);b.free();o=k._obj(m,name,mat);k.add(o,bone='Head');return o
    turned([(.120,-.004),(.183,-.009),(.189,-.004),(.189,.004),(.183,.008),(.120,.006),(.120,-.004)],straw,'brim')
    turned([(.128,.0),(.126,.040),(.124,.092),(.118,.104),(.106,.110),(.05,.111)],straw,'crown')
    turned([(.1325,.006),(.1335,.010),(.1315,.046),(.1300,.049)],green,'ribbon')
    ring=lambda r,z,w,m:k.tube([M@Vector((r*1.04*math.cos(a*math.tau/40),r*math.sin(a*math.tau/40),z)) for a in range(40)],w,m,closed=True,bone='Head')
    ring(.187,0,.0065,edge);ring(.170,.009,.0026,edge);ring(.153,.008,.0026,edge);ring(.119,.103,.0050,edge)
    c=M@Vector((.02,.137,.028));k.box(c,(.052,.012,.030),green,Vector((0,1,0)),bone='Head');k.disc(M@Vector((.02,.147,.028)),Vector((0,1,0)),.013,.008,brass,bone='Head')
