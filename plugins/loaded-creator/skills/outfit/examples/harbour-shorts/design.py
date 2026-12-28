"""Navy sailor shorts with fat turn-ups, two cream stripes and a rope for a belt."""
from mathutils import Vector
def make(k):
    navy=k.mat('#1c2c56',rough=.8,cloth=.5);cream=k.mat('#f4ead8',rough=.7);rope=k.mat('#d9b56a',rough=.9);red=k.mat('#d8432f',rough=.5)
    f=k.form(out=.015);arms=('upperarm','forearm','hand')
    sh=k.cut(f,lambda p,z,t:z not in arms and .165<p.z<.405 and not(p.x<-.07 and abs(p.y)<.052 and .285<p.z<.385),navy,thick=.009,name='shorts')
    k.cut(k.form(out=.026),lambda p,z,t:z not in arms and .160<p.z<.200,cream,thick=.008,name='turn-ups')
    k.hem(sh,rope,r=.0105,where=lambda p:p.z>.39)
    for s in(-1,1):
        for y in(.150,.150):k.seam(sh,[(.03,s*.30,.37),(.03,s*.30,.30),(.03,s*.30,.22)],cream,r=.0060);k.seam(sh,[(-.02,s*.30,.37),(-.02,s*.30,.30),(-.02,s*.30,.22)],cream,r=.0060)
        k.patch(sh,(.2,s*.082,.318),(.062,.052),red,thick=.009)
