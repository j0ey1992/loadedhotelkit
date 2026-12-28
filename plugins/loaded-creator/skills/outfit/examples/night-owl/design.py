"""A character of its own: the owl who minds the front desk at night. Teaches: a skin that melts together, colours on it, a head on one joint,
eyes with a mood, feathers in rows, clothes cut from this figure, and a hat."""
from mathutils import Vector
import math
def make(k):
    brown=k.mat('#7d4c30',rough=.8,cloth=.3);dark=k.mat('#4d2c22',rough=.8,cloth=.3);tawny=k.mat('#b98050',rough=.8,cloth=.3);cream=k.mat('#f3dfbe',rough=.8,cloth=.3)
    teal=k.mat('#0f5f68',rough=.7,cloth=.5);lining=k.mat('#f0c057',rough=.3,metal=1);red=k.mat('#cf3430',rough=.55,cloth=.4);horn=k.mat('#f3a32c',rough=.35,shine=.6);claw=k.mat('#3b2620',rough=.35,shine=.5)
    # The figure: a pear with wings for arms and short, strong legs. Every shape follows the joints that k.zones() prints.
    belly=lambda p,z,t:cream if p.x>.03 and abs(p.y)<.125 and .5<p.z<.88 else None
    body=k.flesh([('ball',(0,0,.735),(.118,.150,.140)),('ball',(.012,0,.590),(.145,.172,.150)),('limb',[(-.02,0,.80,.10),(-.005,0,.93,.09)]),
        ('limb',[(-.026,.165,.765,.062),(-.024,.285,.600,.058),(.012,.322,.480,.052)]),
        ('limb',[(.0,.085,.440,.082),(-.021,.101,.250,.062),(-.036,.113,.115,.046)])],brown,paint=belly)
    # Hands: three broad feathers each, so a wave reads from far away.
    for a,l in((-.55,.105),(0,.125),(.55,.100)):
        k.flesh([('limb',[(.016,.319,.480,.036),(.030+math.sin(a)*l*.55,.334,.480-l*.55,.031),(.044+math.sin(a)*l,.346,.480-l,.017)])],dark if a else brown,bone=None,fine=.006,melt=.006)
    k.scales(body,lambda p,z,t:z in('upperarm','forearm') and t<.95 and abs(p.y)>.19,(.062,.074),None,mats=[brown,tawny,dark])
    k.scales(body,lambda p,z,t:p.x>.02 and abs(p.y)<.10 and .74<p.z<.86,(.044,.050),cream,point=.2)
    # Feathered breeches: short, soft rows down to the ankle, so no part of him is bare.
    k.scales(body,lambda p,z,t:(z=='thigh' or z=='shin') and .125<p.z<.475,(.052,.062),None,mats=[brown,tawny,brown,dark])
    # Feet: three toes in front, one behind.
    for a in(-.5,0,.5):
        k.flesh([('limb',[(-.030,.115,.060,.030),(.045*math.cos(a)-.005,.122+.050*math.sin(a),.032,.026),(.115*math.cos(a)-.005,.128+.105*math.sin(a),.022,.021)])],horn,fine=.006,melt=.005)
        for s in(1,-1):k.ball((.128*math.cos(a)-.002,s*(.129+.118*math.sin(a)),.019),.017,claw,d=(math.cos(a),s*math.sin(a),-.2),squash=1.5,bone=('Left' if s>0 else 'Right')+'ToeBase')
    # The head is one hard piece on its joint: large, wide, with two tufts. That outline is what people remember.
    head=k.flesh([('ball',(0,0,1.035),(.168,.205,.165)),('ball',(.055,.080,1.030),(.118,.108,.112)),('ball',(.03,0,.945),(.125,.150,.080)),('limb',[(-.010,.115,1.130,.060),(-.022,.172,1.235,.036),(-.040,.205,1.325,.010)])],brown,bone='Head',fine=.0075,melt=.012)
    # The pale face is its own shape, so its edge is a clean step and not a painted line.
    k.flesh([('ball',(.098,.080,1.030),(.082,.094,.098)),('ball',(.125,.030,.965),(.060,.050,.045))],cream,bone='Head',fine=.0065,melt=.008)
    for s in(1,-1):   # a brow of longer feathers runs from the beak up into each tuft
        k.flesh([('limb',[(.176,s*.018,1.085,.014),(.166,s*.080,1.136,.024),(.104,s*.140,1.172,.026),(.040,s*.150,1.212,.022),(.000,s*.166,1.245,.016)])],dark,bone='Head',fine=.006,melt=.004,mirror=False)
    k.eye((.128,.079,1.035),.064,'#ffb11c',lid=tawny,open=.10,tilt=.35,look=(1,.10,0))
    for s in(1,-1):   # brass rims: he reads the guest book by moonlight
        k.tube([(.186+.004*math.cos(a),s*.084+.073*math.cos(a),1.033+.073*math.sin(a)) for a in [i/28*2*math.pi for i in range(28)]],.0075,lining,closed=True,bone='Head',sides=10)
    k.tube([(.190,-.013,1.045),(.200,0,1.052),(.190,.013,1.045)],.0065,lining,bone='Head')
    k.flesh([('limb',[(.172,0,1.000,.030),(.212,0,.978,.024),(.222,0,.945,.011)])],horn,bone='Head',fine=.005,melt=.004)
    k.scales(head,lambda p,z,t:p.x<.02 and .93<p.z<1.15 and abs(p.y)<.21,(.070,.080),None,mats=[brown,dark,tawny])
    # The waistcoat is cut from his own shape.
    form=k.form(out=.013,parts=[body]);opening=lambda p:p.x>0 and abs(p.y)<max(0,(p.z-.665)*.62)
    vest=k.cut(form,lambda p,z,t:z in('chest','belly','pelvis','shoulder','upperarm') and .475+.03*abs(p.y)/.17-(.035 if p.x>0 and abs(p.y)<.06 else 0)<p.z<(.845-.35*max(0,abs(p.y)-.09)) and abs(p.y)<(.176 if p.z<.70 else .176-(p.z-.70)*.42) and not opening(p),teal,thick=.010,folds=.002)
    k.hem(vest,lining,r=.0065)
    for i in range(3):
        for y in(.034,-.034):
            c,d=k.front(vest,y,.645-i*.052);k.disc(c+d*.004,d,.0135,.009,lining)
    c,d=k.front(vest,.095,.585);k.patch(vest,c,(.060,.016),lining,thick=.006,turn=-.12)
    k.seam(vest,[(.2,.034,.590),(.2,.062,.560),(.2,.092,.585)],lining,r=.0042,out=.006)
    # The bow tie sits over the collar, well below the beak.
    for s in(1,-1):k.flesh([('ball',(.156,s*.042,.842),(.018,.036,.030),(s*.25,0,0)),('ball',(.158,s*.066,.844),(.015,.014,.036))],red,bone='Neck',fine=.006,melt=.006,mirror=False)
    k.ball((.170,0,.842),.020,red,bone='Neck')
    # A bell captain's cap between the tufts, a little to one side.
    up=Vector((.05,-.16,1)).normalized();c=Vector((-.005,-.012,1.205));k.disc(c,up,.092,.072,teal,bone='Head',sides=36);k.disc(c-up*.026,up,.0965,.018,lining,bone='Head',sides=36);k.disc(c+up*.036,up,.080,.010,red,bone='Head',sides=36);k.ball(c+up*.048,.015,lining,bone='Head')
    k.disc(c+Vector((.093,0,-.002)),(1,0,.05),.021,.010,lining,bone='Head')
