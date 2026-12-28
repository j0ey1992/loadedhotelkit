"""A raincoat for the first one outside: butter yellow, navy piping, three fat toggles, a hood that hangs down the back."""
from mathutils import Vector
import math
def make(k):
    rain=k.mat('#f7b91c',rough=.34,shine=.0);navy=k.mat('#1c2c56',rough=.7,cloth=.4);wood=k.mat('#f4ead8',rough=.45);inside=k.mat('#c97f0c',rough=.7)
    form=k.form(out=.018)
    coat=k.cut(form,lambda p,z,t:z in('belly','chest','shoulder','neck','head') and .355<p.z<.700 or z=='upperarm' or z=='forearm' and t<.70,rain,thick=.010,name='raincoat')
    tails=k.skirt(form,.372,.190,rain,flare=.40,out=.008,waves=(6,.04),thick=.010)
    k.hem(coat,navy,r=.0085,where=lambda p:abs(p.y)>.19 or p.z>.64);k.hem(tails,navy,r=.0085,where=lambda p:p.z<.25)
    # the storm flap down the front, with toggles on cords
    k.cut(k.form(out=.030),lambda p,z,t:p.x>0 and abs(p.y)<.030 and .36<p.z<.690 and z not in('upperarm','forearm','hand'),inside,thick=.006,name='flap')
    for i in range(3):
        c,d=k.front(coat,0,.590-.075*i);c=c+d*.022
        k.tube([c+Vector((-.004,-.052,0)),c+Vector((.004,-.025,.006)),c+Vector((.006,0,0)),c+Vector((.004,.025,.006)),c+Vector((-.004,.052,0))],.0062,navy)
        k.tube([c+Vector((.010,-.024,-.004)),c+Vector((.012,.024,.004))],.0115,wood)
    for s in(-1,1):
        k.patch(tails,(.14,s*.108,.270),(.080,.070),rain,thick=.012);k.patch(tails,(.14,s*.108,.312),(.092,.028),navy,thick=.014)
        k.seam(coat,[(.02,s*.150,.60),(-.02,s*.150,.602),(-.05,s*.145,.59)],navy,r=.0045)
    # the hood lies on the back
    k.flesh([('ball',(-.118,0,.560),(.052,.108,.066)),('limb',[(-.075,.115,.625,.030),(-.115,.060,.600,.040),(-.120,0,.590,.044)])],rain,name='hood')
    k.tube([(-.040,-.135,.640),(-.105,-.085,.640),(-.128,0,.640),(-.105,.085,.640),(-.040,.135,.640)],.011,navy)
    k.seam(tails,[(-.16,0,.35),(-.18,0,.28),(-.2,0,.20)],navy,r=.0045)
