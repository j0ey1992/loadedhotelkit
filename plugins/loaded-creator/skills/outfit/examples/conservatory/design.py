"""A coat for an evening under glass: emerald velvet with a wide pearl shawl collar, a brass waist chain and a skirt that swings."""
from mathutils import Vector
import math
def make(k):
    velvet=k.mat('#0d6b52',rough=.62,cloth=.9);pearl=k.mat('#f3e7d6',rough=.42,cloth=.3);brass=k.mat('#e8ae42',rough=.24,metal=1);dark=k.mat('#07382d',rough=.8);silk=k.mat('#241a2e',rough=.4)
    vee=lambda p:p.x>0 and p.z>.715 and abs(p.y)<(p.z-.715)*.40
    form=k.form(out=.013)
    k.cut(k.form(out=.005),lambda p,z,t:vee(p) and p.z<.885 and z in('chest','belly','shoulder','neck'),silk,thick=.003,name='top')
    coat=k.cut(form,lambda p,z,t:(z in('belly','chest','neck') and .640<p.z<.893 or z=='shoulder' or z=='upperarm' or z=='forearm' and t<.80) and not vee(p),velvet,thick=.007,name='coat')
    tails=k.skirt(form,.655,.385,velvet,flare=.40,open=.85,waves=(8,.055),thick=.008)
    k.hem(tails,brass,r=.0045,where=lambda p:p.z<.62)
    # the shawl collar: widest over the breast, up and round behind the neck
    k.cut(k.form(out=.024),lambda p,z,t:z not in('upperarm','forearm','hand') and p.z<.888 and not vee(p) and (p.x>0 and p.z>.712 and abs(p.y)<(p.z-.715)*.40+.050*math.sin(min(1,(p.z-.712)/.10)*math.pi/2) or p.x<=0 and p.z>.845 and abs(p.y)<.10),pearl,thick=.007,name='collar')
    # deep turned cuffs
    cuff=k.cut(k.form(out=.021),lambda p,z,t:z=='forearm' and .56<t<.83,pearl,thick=.006,name='cuff');k.hem(cuff,brass,r=.0032,where=lambda p:p.z>.60)
    # the waist: a dark band and a chain that hangs from it
    k.cut(k.form(out=.017),lambda p,z,t:z in('belly','pelvis') and .636<p.z<.668,dark,thick=.005,name='band')
    c,d=k.front(coat,0,.652);k.disc(c+d*.011,d,.021,.010,brass);k.ball(c+d*.018,.010,velvet,d,squash=.6)
    for s in(-1,1):
        k.seam(coat,[(.05,s*.075,.80),(.07,s*.062,.72),(.07,s*.058,.67)],dark,r=.0022)
        k.seam(coat,[(-.08,s*.055,.83),(-.08,s*.045,.74),(-.08,s*.05,.67)],dark,r=.0022)
        k.patch(tails,(.07,s*.16,.570),(.066,.020),pearl,thick=.006,turn=s*.25)
        for i in range(2):c,d=k.on(tails,(.14,s*(.052+.016*i),.61-.05*i));k.disc(c+d*.005,d,.0095,.008,brass)
    c,d=k.back(coat,0,.655)
    for s in(-1,1):c,d=k.back(coat,s*.028,.655);k.disc(c+d*.010,d,.010,.008,brass)
