"""Ankle boots in oxblood leather with a cream toe cap, a stacked heel and laces that end in a bow."""
from mathutils import Vector
def make(k):
    ox=k.mat('#7a1f2b',rough=.34,shine=.3);cream=k.mat('#efe2c6',rough=.45,shine=.2);sole=k.mat('#2a1a16',rough=.7);brass=k.mat('#e2a63a',rough=.25,metal=1)
    f=k.form(out=.007,fine=.0065,smooth=5,parts=['Court trainers','Ankles'])
    low=min(v.co.z for v in f.data.vertices) if hasattr(f,'data') else 0
    boot=k.cut(f,lambda p,z,t:p.z>low+.014 and p.z<.172,ox,thick=.006,folds=0,name='boot');k.hem(boot,cream,r=.0062,where=lambda p:p.z>.13)
    k.cut(k.form(out=.012,fine=.0065,smooth=5,parts=['Court trainers','Ankles']),lambda p,z,t:p.x>.082 and low+.014<p.z<.09,cream,thick=.004,folds=0,name='cap')
    k.cut(k.form(out=.015,fine=.0065,smooth=5,parts=['Court trainers']),lambda p,z,t:p.z<low+.026,sole,thick=.008,folds=0,name='sole')
    for s in(-1,1):
        for i in range(4):
            x,z=.060-.018*i,.078+.024*i
            k.seam(boot,[(x+.05,s*.094-.026,z+.015),(x+.07,s*.094,z+.026),(x+.05,s*.094+.026,z+.015)],cream,r=.0055)
