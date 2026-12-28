"""A night porter's jacket: burgundy wool, velvet lapels, brass buttons in two rows and braid on the shoulders."""
from mathutils import Vector
import math
def make(k):
    wool=k.mat('#6d1730',rough=.86,cloth=.5);velvet=k.mat('#1b0f1d',rough=.62,cloth=.9);brass=k.mat('#e2a63a',rough=.24,metal=1);braid=k.mat('#d79a35',rough=.42,metal=.75);shirt=k.mat('#f4eee4',rough=.8)
    form=k.form(out=.017)
    # the jacket: down over the hips, long sleeves to the wrist, a V left open at the front
    vee=lambda p:p.x>0 and p.z>.66 and abs(p.y)<(p.z-.66)*.42
    body=lambda p,z,t:(z in('belly','chest','shoulder') and p.z<.845 or z in('pelvis','thigh') and p.z>.43 or z=='upperarm' or z=='forearm' and t<.93)
    skirt=lambda p,z,t:Vector((p.x,p.y*.8,0)).normalized()*max(0,.53-p.z)*.28 if p.z<.53 and z in('pelvis','thigh','belly') else None
    under=k.cut(k.form(out=.007),lambda p,z,t:vee(p) and p.z<.85 and z in('chest','belly','shoulder','neck'),shirt,thick=.004,name='shirt')
    coat=k.cut(form,lambda p,z,t:body(p,z,t) and not vee(p),wool,thick=.009,flare=skirt,name='jacket')
    k.hem(coat,braid,r=.0052,where=lambda p:p.z<.5 or abs(p.y)>.27)
    # velvet lapels, cut from the same shape and a little further out
    k.cut(k.form(out=.030),lambda p,z,t:p.x>0 and .655<p.z<.842 and abs(p.y)<(p.z-.66)*.42+.052*math.sin(min(1,(p.z-.655)/.12)*math.pi/2) and not vee(p),velvet,thick=.006,name='lapel')
    for s in(-1,1):
        for i in range(4):
            c,d=k.on(coat,(.3,s*(.052+.006*i),.48+.055*i));k.disc(c+d*.006,d,.0125,.009,brass);k.ball(c+d*.011,.006,brass,d,squash=.5)
        c,d=k.on(coat,(-.02,s*.165,.93));k.box(c+d*.006,(.075,.062,.012),braid,d)
        for a in range(7):q=Vector((-.055+.018*a,s*.205,.0));c,d=k.on(coat,(q.x,q.y,.86));k.ball(c+d*.004+Vector((0,s*.006,-.006)),.0085,brass,squash=1.7)
        for i in range(3):c,d=k.on(coat,(.12,s*(.285+.008*i),.53-.022*i));k.disc(c+d*.005,d,.0075,.007,brass)
    # what makes it a tailored thing: a front edge, two flap pockets, a chest pocket with a white square, panel seams and a back seam
    line=k.mat('#46101f',rough=.9)
    k.seam(coat,[(.3,.012,.665),(.3,.016,.56),(.3,.02,.455)],line,r=.0032)
    for s in(-1,1):
        k.patch(coat,(.2,s*.115,.515),(.078,.03),velvet,thick=.007,turn=s*.12)
        k.seam(coat,[(.05,s*.2,.72),(.09,s*.17,.6),(.1,s*.155,.47)],line,r=.0022)
        k.seam(coat,[(-.2,s*.1,.8),(-.2,s*.085,.62),(-.2,s*.1,.46)],line,r=.0022)
        k.seam(coat,[(.06,s*.36,.50),(-.02,s*.36,.515),(-.09,s*.33,.52)],velvet,r=.004)
    k.seam(coat,[(-.3,0,.8),(-.3,0,.6),(-.3,0,.45)],line,r=.0026)
    k.patch(coat,(.2,.105,.71),(.044,.013),velvet,thick=.005);c,d=k.on(coat,(.2,.105,.722));k.box(c+d*.004,(.026,.017,.004),shirt,d)
