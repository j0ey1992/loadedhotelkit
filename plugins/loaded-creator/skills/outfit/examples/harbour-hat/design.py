"""A knitted hat in navy and cream with a thick turn-up and a big red bobble."""
from mathutils import Vector
import math,bmesh,bpy
def make(k):
    navy=k.mat('#22366b',rough=.95,cloth=.6);cream=k.mat('#f4ead8',rough=.95,cloth=.6);red=k.mat('#d8432f',rough=.95,cloth=.8)
    # knitted ribs, turned round the crown of his head
    def turned(rows,mat,ribs,name):
        N=176;b=bmesh.new();R=[]
        for r,z,h in rows:
            R.append([])
            for i in range(N):
                a=i*math.tau/N;q=r+h*abs(math.cos(a*ribs/2));R[-1].append(b.verts.new((.035-.10*(z-1.1)+q*1.06*math.cos(a),q*math.sin(a),z+.035*math.cos(a)*max(0,1.32-z)/.3)))
        for u,v in zip(R,R[1:]):
            for i in range(N):b.faces.new((u[i],u[(i+1)%N],v[(i+1)%N],v[i]))
        b.faces.new(R[-1]);bmesh.ops.recalc_face_normals(b,faces=b.faces);m=bpy.data.meshes.new(name);b.to_mesh(m);b.free();o=k._obj(m,name,mat);k.add(o,bone='Head')
    dome=lambda z:.262*math.sqrt(max(0,1-((z-1.10)/.190)**2.4))
    z=lambda i:1.10+.180*i/12
    turned([(dome(z(i)),z(i),.009) for i in range(0,6)],navy,44,'knit');turned([(dome(z(i)),z(i),.010) for i in range(5,8)],cream,44,'band');turned([(dome(z(i)),z(i),.009) for i in range(7,13)],navy,44,'top')
    turned([(.262,1.062,.010),(.284,1.066,.012),(.292,1.085,.013),(.292,1.120,.013),(.284,1.138,.012),(.262,1.142,.010)],cream,44,'turn-up')
    k.flesh([('ball',(-.005,0,1.286),(.050,.050,.044))],red,bone='Head',name='bobble')
