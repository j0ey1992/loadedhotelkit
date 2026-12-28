"""A two-seat sofa. What to learn here: every tile keeps a full cushion, the arms are slim and at the very ends, the wood frame and the legs are separate things,
and there are three materials that differ: soft cloth, polished wood, brass."""
from kit import *
CLOTH=mat('cloth','#d4643f',.55,bump=.16,scale=70,vary=.05,sheen=.2)      # the main colour: bright enough to stand out from every floor
SHADE=mat('shade','#9c3f2b',.55,bump=.16,scale=70,sheen=.15)              # the same cloth, deeper, for the body behind and under the cushions
PIPE=mat('pipe','#f0b48c',.5)                                             # piping: lighter, so the edge of each cushion reads
WOOD=mat('wood','#5a2f1f',.28,coat=.8,vary=.2,scale=30);BRASS=mat('brass','#dca04c',.26,1);BLUE=mat('blue','#1f5a78',.5,bump=.15,scale=70,sheen=.2);THREAD=mat('thread','#e9d9b8',.7)
def make(state):
    L=2;arm=.14
    # legs, then the frame they carry
    for x in(-.84,.84):
        for y in(-.33,.33):leg(x,y,.2,WOOD,.06,.036,foot=BRASS)
    extrude(outline(L-.04,.90,.12),.13,0,0,.18,WOOD,.03);ringline(outline(L-.035,.905,.12),.012,BRASS,0,0,.30)
    # the padded body behind the back cushions, round at its shoulders
    extrude(outline(L-.04,.84,(.22,.22,.08,.08)),.13,0,.455,.70,SHADE,.04,rx=pi/2)
    # guests see the back too: two gold-lined panels instead of an empty wall
    for x in(-.47,.47):Q=outline(.78,.44,.12);extrude(Q,.02,x,.468,.70,CLOTH,.008,rx=pi/2);ringline(Q,.013,BRASS,x,.470,.70,rx=pi/2)
    for i in range(L):
        x=-.5+i;inside=.045 if i==0 else -.045;w=1-arm+.03
        pad(w,.76,.23,.12,x+inside,-.07,.435,CLOTH,crown=.025,round=.09,piping=PIPE,sag=.012)                                    # the seat: its top is at height x 0.8165
        pad(w-.02,.60,.20,(.18,.18,.05,.05),x+inside,.255,.80,CLOTH,crown=.035,round=.09,rx=pi/2-.13,piping=PIPE,buttons=[(-.18,.06),(.18,.06)],button=SHADE)
    for s in(-1,1):pad(.90,.50,arm,(.18,.12,.06,.12),s*(1-arm/2-.01),0,.53,CLOTH,crown=.02,round=.068,rx=pi/2,rz=pi/2,piping=PIPE)
    # one scatter cushion in a second colour. It is loose, so it never belongs in front of a guest
    n=len(Item.cur.objs);pad(.40,.40,.16,.05,-.70,.06,.76,BLUE,crown=.02,round=.07,pinch=.05,rx=pi/2-.34,rz=.15,stitch=(THREAD,.045));Item.cur.never|=set(Item.cur.objs[n:])
