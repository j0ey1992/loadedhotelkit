"""Red rubber boots, a size too big, with a cream band and thick soles."""
def make(k):
    red=k.mat('#d8432f',rough=.18,shine=.6);cream=k.mat('#f4ead8',rough=.35);sole=k.mat('#f4ead8',rough=.6)
    P=['Paws','Ankles','Legs'];f=k.form(out=.018,fine=.0075,smooth=22,parts=P)
    boot=k.cut(f,lambda p,z,t:.012<p.z<.150,red,thick=.008,folds=0,name='boot');k.hem(boot,cream,r=.0105,where=lambda p:p.z>.12)
    k.cut(k.form(out=.026,fine=.0075,smooth=22,parts=P),lambda p,z,t:-.02<p.z<.022,sole,thick=.009,folds=0,name='sole')
    k.cut(k.form(out=.023,fine=.0075,smooth=22,parts=P),lambda p,z,t:.098<p.z<.116,cream,thick=.005,folds=0,name='band')
