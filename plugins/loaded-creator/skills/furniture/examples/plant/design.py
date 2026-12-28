"""A fern in a glazed pot. What to learn here: few broad leaves with a pale rib in two greens, not hundreds of thin ones that turn to noise; the pot has a foot, a rim and dark soil inside."""
from kit import *
import parts as p
GLAZE=mat('glaze','#e9b44c',.16,coat=1);FOOT=mat('foot','#6b3a24',.4,coat=.4);SOIL=mat('soil','#2c1a14',.9,bump=.5,scale=40);LEAF=mat('leaf',rough=.42,attr=True,coat=.35);RIB=mat('rib','#b9e07a',.5);STRIPE=mat('stripe','#f7ead0',.2,coat=1)
def make(state):
    disc(.23,.05,0,0,0,FOOT,.015);lathe([(.20,.05),(.27,.12),(.32,.26),(.325,.36),(.30,.42),(.315,.44),(.335,.455),(.335,.48),(.30,.485),(.275,.455),(.27,.42)],0,0,0,GLAZE,cap=False);p.loop(.322,.27,STRIPE,.016);disc(.285,.02,0,0,.42,SOIL,.005)
    V=[];F=[];C=[];q=random.Random(3)
    for n,L,el,W,up in((7,.47,.50,.22,0),(6,.62,.98,.22,.03),(5,.68,1.30,.20,.06)):
        for i in range(n):
            a=(i+.5*(n%2)+q.uniform(-.12,.12))*2*pi/n;p.oval(V,F,C,Vector((.05*math.cos(a),.05*math.sin(a),.43+up)),a,el,L*q.uniform(.94,1.05),W,'#12602f','#3fae4d' if i%2 else '#58c25a',rib=RIB,droop=.34)
    coloured(V,F,C,LEAF)
