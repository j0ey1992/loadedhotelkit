"""An armchair from a 1930s picture palace: 1 by 1 tile. Green velvet, polished walnut, brass.
The thing to remember: the back is a stuffed velvet fan, its ribs opening like the plasterwork round an old cinema screen."""
from kit import *
VELVET=mat('velvet','#17905a',.62,bump=.12,scale=70,vary=.06,sheen=.45)
DEEP=mat('deep','#0f5a3c',.55,bump=.12,scale=70,sheen=.2)
PIPE=mat('pipe','#c9e6a8',.5)
WALNUT=mat('walnut','#4a2217',.24,coat=.8,vary=.2,scale=30)
EBONY=mat('ebony','#2a1a18',.22,coat=.9)
BRASS=mat('brass','#eab254',.3,1)
RIBS=7;RX=.465;RZ=.64;HUB=.665          # the fan: how many ribs, half its width, its height, where its ribs meet
def edge(a,s=1):
    """The scalloped edge of the fan, a from 0 (right) to pi (left)."""
    k=1+.075*abs(math.sin(a*RIBS))**.6;return s*RX*k*math.cos(a)/1.03,s*RZ*k*math.sin(a)/1.03
def fan(t,m,mw,na=RIBS*18,nr=26):
    """The stuffed ribs, lying flat, their round side up."""
    V=[];F=[]
    for i in range(na+1):
        a=pi*i/na;ex,ey=edge(a);u=(a*RIBS/pi)%1*2-1
        if i==na or i==0:u=1
        rib=math.sqrt(max(0,1-abs(u)**2.6))
        for j in range(nr+1):
            r=1-(1-j/nr)**1.6;q=min(1,(1-r)/.13);roll=math.sqrt(max(0,1-(1-q)**2));V.append((ex*r,ey*r,t*roll*(.42+.58*rib*min(1,r*2.2))))
    n=nr+1;F=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(na) for j in range(nr)]
    o=mesh(V,F);o.matrix_world=mw;return add(o,m)
def make(state):
    # a stepped plinth, dark, with a brass line on each step
    slab(.88,.84,.07,.10,0,0,0,EBONY,.015)
    slab(.94,.90,.12,.13,0,0,.07,WALNUT,.02);ringline(outline(.945,.905,.13),.012,BRASS,0,0,.085);ringline(outline(.945,.905,.13),.012,BRASS,0,0,.175)
    # the body under the cushion and behind it
    box(.74,.70,.16,0,-.06,.18,DEEP,.03)
    extrude(outline(.93,.50,.05),.15,0,.44,.435,DEEP,.03,rx=pi/2)      # as high as the guest's lap, so that it hides the guest from behind
    Q=outline(.74,.30,.07);extrude(Q,.03,0,.457,.44,VELVET,.012,rx=pi/2);ringline(Q,.015,BRASS,0,.455,.44,rx=pi/2)
    # the fan, ribbed on both sides, a brass edge between the two
    lean=.10;y=.355
    P=[edge(pi*i/(RIBS*14),1.0) for i in range(RIBS*14+1)]
    extrude(P,.05,0,y+.025,HUB,DEEP,.01,rx=pi/2-lean)
    front=T(0,y-.022,HUB,pi/2-lean);fan(.085,VELVET,front)
    fan(.05,VELVET,T(0,y+.022,HUB,pi/2-lean)@Matrix.Scale(-1,4,(0,0,1)))
    tube([(*p,.034) for p in P],.021,BRASS,mw=T(0,y,HUB,pi/2-lean),res=4)
    # on the back the ribs rise from a half sun of brass
    H=[(.13*math.cos(a),.13*math.sin(a)) for a in np.linspace(0,pi,25)]
    extrude(H,.06,0,y+.095,HUB+.01,BRASS,.012,rx=pi/2-lean)
    box(.90,.16,.05,0,.373,HUB-.02,WALNUT,.018)
    # the seat
    pad(.735,.72,.22,(.05,.05,.13,.13),0,-.075,.435,VELVET,crown=.025,round=.09,piping=PIPE,sag=.012)
    # a roll in the small of the back closes the gap between the cushion and the fan
    pad(.73,.20,.15,.08,0,.235,.625,VELVET,crown=.015,round=.075,rx=pi/2-.1)
    # arms: velvet sides, and a walnut band that runs forward and falls over the front like water
    for s in(-1,1):
        x=s*.425;A=[(.30,.18),(.30,.74)]+[(-.24-.18*math.sin(a),.56+.18*math.cos(a)) for a in np.linspace(0,pi/2,14)]+[(-.42,.18)]
        extrude([(b,z) for b,z in A],.12,x-.06,0,0,VELVET,.02,rx=pi/2,rz=pi/2)
        B=[(.30,.755)]+[(-.24-.195*math.sin(a),.56+.195*math.cos(a)) for a in np.linspace(0,pi/2,20)]+[(-.435,.19)]
        C=[(.30,.715)]+[(-.24-.155*math.sin(a),.56+.155*math.cos(a)) for a in np.linspace(0,pi/2,20)]+[(-.395,.19)]
        extrude(B+C[::-1],.14,x-.07,0,0,WALNUT,.012,rx=pi/2,rz=pi/2)
        tube([(x,b-.003,z+.003) for b,z in B],.019,BRASS,res=4)          # one bold line, not three fine ones
        # three speed lines on the outside, each shorter than the one above
        for k,(z,l) in enumerate(((.60,.50),(.53,.38),(.46,.26))):tube([(x+s*.064,.24,z),(x+s*.064,.24-l,z)],.017,BRASS,res=3)
