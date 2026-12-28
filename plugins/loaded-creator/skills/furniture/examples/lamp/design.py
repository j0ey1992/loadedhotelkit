"""A floor lamp that a guest can switch. What to learn here: state 0 is off and state 1 is on, the shade itself lights up, and glow() paints the warm air around it.
The foot is heavy and dark, so a thin thing still stands firmly on the floor."""
from kit import *
import parts as p
IRON=mat('iron','#2b3040',.34,coat=.6);BRASS=mat('brass','#dca04c',.24,1);LINEN=mat('linen','#f3e2c0',.7,bump=.08,scale=90);LIT=mat('lit','#ffb760',.6,emit=.95);TRIM=mat('trim','#c4543a',.5);BULB=mat('bulb','#fff0c8',.3,emit=3)
def make(state):
    disc(.33,.075,0,0,0,IRON,.03);disc(.25,.035,0,0,.07,BRASS,.015);lathe([(.13,.1),(.07,.14),(.045,.2),(.04,.24)],0,0,0,IRON)
    tube([(0,0,.2),(0,0,1.18)],.032,BRASS);ball(.062,0,0,.68,IRON)                                                      # a ball half way: one clear detail beats ten tiny ones
    shade=[(.36,1.02),(.365,1.03),(.225,1.50),(.215,1.505),(.21,1.49),(.345,1.03)]
    lathe(shade,0,0,0,LIT if state else LINEN,96,cap=False);p.loop(.362,1.028,TRIM,.016);p.loop(.222,1.50,TRIM,.014)
    for a in(0,2.1,4.2):tube([(0,0,1.46),(.215*math.cos(a),.215*math.sin(a),1.49)],.009,BRASS)
    ball(.075,0,0,1.2,BULB if state else LINEN);ball(.035,0,0,1.55,BRASS);tube([(.10,-.12,1.10),(.10,-.12,.92)],.007,BRASS);ball(.022,.10,-.12,.90,TRIM)
    if state:glow(0,0,1.24,1.15,'#ffbe68',.42)
