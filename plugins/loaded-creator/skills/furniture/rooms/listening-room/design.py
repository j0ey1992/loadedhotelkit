"""A listening room at dusk: walnut slats, a lit record shelf, a tall window to the evening, a stone floor with a sunken-looking rug.
The order that works: floor, edge, walls, one thing on each wall that people remember, then lights that explain themselves."""
from kit import *
from parts import *

HEIGHT = 4.0  # how high the walls reach, in tiles


def make():
    stone = mat('stone', '#cdb793', .22, kind='stone', coat=.3)
    joint = mat('joint', '#6f5c42', .7)
    walnut = mat('walnut', '#5b3a24', .38, kind='wood', coat=.25)
    dark = mat('dark', '#2a1b16', .5)
    plaster = mat('plaster', '#3c3350', .85, bump=.18, scale=34)
    brass = mat('brass', '#c89a4c', .26, metal=.9)
    glow_ = mat('strip', '#ffca86', emit=3.2)

    # Floor: a dark bed, then real slabs with a small gap. Follow floors(), so steps and missing tiles just work.
    for x, y, z in floors():
        bx(x - .5, x + .5, y - .5, y + .5, z - .42, z - .02, dark, 0)
        bx(x - .488, x + .488, y - .488, y + .488, z - .05, z, stone, .012, seg=2)
    # A woven rug with a brass line, a finger thick.
    rug = mat('rug', '#7a2438', .95, bump=.9, scale=130, vary=.14, sheen=.3)
    cx, cy = (W - 1) / 2, (D - 1) / 2
    slab(W * .56, D * .5, .035, .3, cx, -cy, 0, rug, .015)
    ringline(outline(W * .56 - .36, D * .5 - .36, .2), .012, mat('thread', '#d9ab5e', .5, metal=.4), cx, -cy, .036)

    x1, y1, top = W - .5, D - .5, HEIGHT - .35
    # Left wall, along x = -.5: slats from floor to ceiling, broken by a tall window.
    bx(-.95, -.72, -.95, y1, -.42, top, plaster, .01)
    w0, w1 = D * .34, D * .34 + 2.6
    y = -.42
    while y < y1 - .04:
        if not w0 - .12 < y < w1 + .04:
            bx(-.72, -.56, y, y + .09, .22, top, walnut, .012, seg=2)
        y += .17
    sky_ = mat('dusk', '#f08a55', emit=1.15)
    high = mat('dusk2', '#5a4b9c', emit=.9)
    bx(-.715, -.70, w0, w1, .7, 1.7, sky_, 0)
    bx(-.715, -.70, w0, w1, 1.7, top - .35, high, 0)
    for n, (a, h) in enumerate(((.15, 1.15), (.62, 1.7), (1.1, .95), (1.5, 1.45), (2.05, 1.05))):  # a far town
        bx(-.70, -.69, w0 + a, w0 + a + .4, .7, .7 + h, mat('town%d' % (n % 2), ('#2c2350', '#3a2d63')[n % 2], .9), 0)
    for a in (w0, (w0 + w1) / 2, w1):
        bx(-.72, -.54, a - .05, a + .05, .55, top - .25, brass, .012)
    for z in (.6, 1.95, top - .3):
        bx(-.72, -.56, w0, w1, z - .04, z + .04, brass, .012)
    bx(-.86, -.42, w0 - .12, w1 + .12, .46, .58, walnut, .03)

    # Right wall, along y = -.5: a lit shelf with records, a big round speaker on each side.
    bx(-.95, x1, -.95, -.72, -.42, top, plaster, .01)
    s0, s1 = W * .28, W * .74
    bx(s0 - .12, s1 + .12, -.74, -.40, .22, 2.75, walnut, .04)
    for x in (s0 - .06, s1 + .06):
        bx(x - .06, x + .06, -.42, -.08, .22, 2.75, walnut, .02)
    bx(s0 - .12, s1 + .12, -.42, -.08, 2.67, 2.79, walnut, .02)
    pal = ('#c8443c', '#e0a13a', '#2f7f86', '#ece0c8', '#5a4b9c', '#26324f')
    for row in range(3):
        z = .42 + row * .77
        bx(s0, s1, -.42, -.395, z, z + .62, dark, .01)
        bx(s0, s1, -.42, -.10, z - .06, z, walnut, .01)
        bx(s0, s1, -.38, -.35, z + .60, z + .625, glow_, 0)
        x = s0 + .05
        while x < s1 - .1:
            t = R.uniform(.03, .075)
            h = R.uniform(.44, .5)
            c = R.choice(pal)
            bx(x, x + t, -.38, -.13, z + .005, z + h, mat('record' + c, c, .5, coat=.2), .006, seg=2)
            x += t + .008 + (.22 if R.random() < .06 else 0)
    for x in (s0 - .95, s1 + .95):
        if .2 < x < x1 - .6:
            lathe([(0, .0), (.50, .0), (.56, .05), (.56, .12), (.46, .13), (.40, .05), (.16, .03), (.13, .09), (0, .12)], 0, 0, 0, dark)
            o = Item.cur.objs[-1]
            o.matrix_world = T(x, .60, 1.75, rx=pi / 2) @ T(0, 0, 0)
            loop(.56, 0, brass, .016)
            Item.cur.objs[-1].matrix_world = T(x, .47, 1.75, rx=pi / 2)

    # Skirting, a picture rail with light hidden behind it, and a cap: edges are what make it look built.
    bx(-.74, -.44, -.5, y1, 0, .2, walnut, .025)
    bx(-.5, x1, -.74, -.44, 0, .2, walnut, .025)
    bx(-1.0, -.46, -1.0, y1 + .04, top, top + .22, walnut, .03)
    bx(-.47, x1 + .04, -1.0, -.46, top, top + .22, walnut, .03)
    bx(-.50, -.47, -.4, y1 - .1, top - .05, top - .01, glow_, 0)
    bx(-.4, x1 - .1, -.50, -.47, top - .05, top - .01, glow_, 0)

    # Light: calm from everywhere, warm from the shelf, orange from the window.
    studio(strength=.8)
    for k in range(3):
        lamp(s0 + (s1 - s0) * (k + .5) / 3, .7, 1.7, 22)
    area((-.3, (w0 + w1) / 2, 2.1), (4, (w0 + w1) / 2 + 1, 0), 2.4, 2.2, 150, '#ff9a63')
