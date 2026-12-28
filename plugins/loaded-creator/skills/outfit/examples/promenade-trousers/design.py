"""Wide cream trousers for walking slowly past everyone: a high waist, six brass sailor buttons, a green stripe down each leg."""
from mathutils import Vector
import math
def make(k):
    cream=k.mat('#efe2c6',rough=.82,cloth=.5);green=k.mat('#1f5a45',rough=.7,cloth=.4);brass=k.mat('#e2a63a',rough=.25,metal=1);dark=k.mat('#b79d6e',rough=.9)
    def wide(p,z,t):
        s=1 if p.y>0 else -1;c=Vector((.0,s*.088,0));d=Vector((p.x-c.x,p.y-c.y,0));f=max(0,min(1,(.31-p.z)/.24))
        return d.normalized()*(.052*f**1.1) if d.length>.01 and f>0 else None
    legs=k.cut(k.form(out=.009),lambda p,z,t:z not in('upperarm','forearm','hand') and .062<p.z<.735,cream,thick=.008,flare=wide,name='trousers')
    k.hem(legs,cream,r=.0065,where=lambda p:p.z<.2)
    band=k.cut(k.form(out=.021),lambda p,z,t:z not in('upperarm','forearm','hand') and .690<p.z<.735,green,thick=.006,name='waistband')
    for s in(-1,1):
        k.seam(legs,[(.0,s*.30,z) for z in(.67,.56,.45,.34,.23,.10)],green,r=.0075)
        for i in range(3):
            c,d=k.front(legs,s*(.034+.010*i),.655-.045*i);k.disc(c+d*.004,d,.0125,.008,brass)
        k.seam(legs,[(.3,s*.088,.50),(.3,s*.090,.36),(.3,s*.092,.12)],dark,r=.0024)
        k.patch(legs,(-.2,s*.062,.590),(.052,.018),green,thick=.007)
    k.seam(legs,[(.3,-.052,.675),(.3,-.070,.555),(.3,-.030,.515),(.3,.030,.515),(.3,.070,.555),(.3,.052,.675)],dark,r=.0026)
