"""A round side table. What to learn here: the top has thickness and a moulded edge, the legs meet a ring that holds them, and what stands on it is large enough to see on a phone."""
from kit import *
import parts as p
WALNUT=mat('walnut','#7c4327',.24,coat=.9,vary=.22,scale=26);DARK=mat('dark','#45231a',.3,coat=.7);BRASS=mat('brass','#dca04c',.24,1);CUP=mat('cup','#f4efe4',.18,coat=1);TEA=mat('tea','#7a3512',.1,coat=1);BOOK=mat('book','#1f5a78',.5);PAGE=mat('page','#efe3c6',.8);RED=mat('red','#b63a35',.45)
def make(state):
    for i in range(3):
        a=pi/2+i*2*pi/3;c,s=math.cos(a),math.sin(a);p.limb([(c*.22,s*.22,.50),(c*.17,s*.17,.30),(c*.36,s*.36,.03)],.046,.034,DARK);ball(.045,c*.36,s*.36,.045,BRASS)
    p.loop(.185,.27,BRASS,.018)
    lathe([(.30,.49),(.40,.51),(.44,.545),(.455,.575),(.45,.605),(.425,.612)],0,0,0,WALNUT);p.loop(.452,.578,BRASS,.013);p.loop(.33,.613,DARK,.007)
    # two things on top, each with its own thickness
    box(.36,.26,.05,-.10,.09,.612,BOOK,.012,rz=.3);box(.335,.24,.034,-.106,.082,.62,PAGE,.004,rz=.3);box(.30,.22,.045,-.09,.10,.662,RED,.012,rz=-.12)
    lathe([(.10,.612),(.15,.622),(.155,.632),(.09,.628)],.16,-.17,0,CUP);lathe([(.045,.628),(.075,.65),(.092,.70),(.096,.745),(.088,.745),(.082,.70)],.16,-.17,0,CUP);disc(.084,.006,.16,-.17,.725,TEA,.002);tube([(.25,-.17,.725),(.30,-.17,.715),(.295,-.17,.675),(.235,-.17,.665)],.013,CUP)
