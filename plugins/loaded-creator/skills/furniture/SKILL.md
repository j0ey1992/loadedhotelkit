---
name: furniture
description: Design furniture for Loaded Hotel in the hotel's own style, from an idea, a sketch or a Blender file to a finished package. Use when somebody wants to make, change, check or send a sofa, chair, bed, table, lamp, plant, rug, sign or any other piece for a Loaded Hotel room.
---

# Furniture for Loaded Hotel

You build one piece as a small Blender model written in Python. The workshop draws it from the hotel's own viewpoint, in the hotel's own light, and packs the game's own file. Never draw the piece with an image model.

## 1. Look first, every time

Open these two pictures before you write anything. They decide more than the text does.

- [look/right-and-wrong.jpg](look/right-and-wrong.jpg): four faults that get a piece refused, each beside the right way.
- [look/hotel.jpg](look/hotel.jpg): six finished pieces of the hotel. Yours will stand between them.

Then read the example nearest to the wish. Its comments say what it teaches.

| Example | Teaches |
|---|---|
| `examples/sofa/design.py` | seats, cushions, arms, frame, legs, a loose cushion |
| `examples/armchair/design.py` | one seat for one tile, a carved back, arms with bands |
| `examples/lamp/design.py` | on and off, light in the air, a thin thing that still reads |
| `examples/table/design.py` | a moulded top, legs that carry it, things standing on it |
| `examples/plant/design.py` | leaves, a glazed pot |
| `examples/aquarium/design.py` | glass, water, things inside a case, doors, light that fills a tank |

## 2. The commands

`<kit>` is the `workshop` folder beside this file. Run them in the maker's own project; pieces go in `furniture/<name>`.

```
python <kit>/loaded.py start                         once: fetches Blender
python <kit>/loaded.py new velvet-sofa --like sofa   start from an example
python <kit>/loaded.py draft velvet-sofa             front and back, a few seconds
python <kit>/loaded.py show velvet-sofa              the finished drawing, up to two minutes
python <kit>/loaded.py check velvet-sofa             what must be repaired
python <kit>/loaded.py pack velvet-sofa              the package, in send/
python <kit>/loaded.py model velvet-sofa             the same piece for a room or game of yours: assets/velvet-sofa.glb
```

Run `start` first. Any Python 3.9 or newer will do; it fetches Blender by itself (370 MB, once, into `~/.cache/loaded-creator`, or into the folder in `LOADED_HOME`; `LOADED_BLENDER` names a Blender you have already). On a cloud machine whose internet closes while you work, make `start` its setup command.

A piece's name is English, in small letters and dashes. You choose it; the `title` guests read is in `piece.json`.

## 3. How to work

1. Ask at most one question, and only if the wish could mean two very different things. Otherwise choose and say what you chose.
2. Write down in one line each: what the object is, its size in tiles, two or three materials that differ, one main colour, one clear detail people will remember.
3. `new`, then shape it in `design.py`. Delete everything of the example that the new piece does not need: a recoloured example is refused.
4. `draft`, **open the picture**, name the weakest thing in it, repair that, and draft again. At least three rounds; a `show` counts as one.
5. `show`, then open all three pictures: `turns.png` (every side, guests on the seats), `beside.png` (between the hotel's own), `icon.png` (the shop).
6. Judge it with the list below. Repair and `show` again until every answer is yes.
7. Fill in `title` and `maker` in `piece.json`. Ask the maker whether it is all their own work, unless they have said so already, and only then set `own_work` to true. Run `pack`.
8. Give them the ZIP in `send/` and this address: **https://loadedhotel.com/creators/send**. They sign in there with their hotel character and choose the file. In the cloud, commit and push `send/` after the first good `draft`, after every `show` and after `pack`: the hotel's page shows those pictures, and its Send button takes the packed ones.

**A line of furniture** is a set that belongs together: six to ten pieces, such as sofa, chair, table, lamp, rug, cabinet, plant and something nobody expects. Settle the family first and write it down: two or three materials, one main colour and one accent, one shape that returns in every piece (an arch, a scallop, a stepped foot), one light. Put those materials in one file, `furniture/<line>-style.py`, and copy that part to the top of each `design.py`, so they are truly the same. Make the largest piece first and finish it; the others follow it. Give every piece the same `"line"` in `piece.json`: they are shown, judged and sold together. Each needs an outline of its own; eight boxes with the same trim are not a line.

Show the maker `beside.png`, not a description of it.

## 4. Is it good enough?

- Would somebody say what it is within a second, at the size in `beside.png`?
- Does it hold its own beside the hotel's pieces: as rich, as solid, as clear?
- Are there at least two materials that react differently to light: cloth and wood, stone and brass?
- Does it have what the real object has at that size: seams, piping, buttons, a frame, legs, handles, thickness?
- Is there one main colour, strong enough to stand out from wood, pale stone and a dark hall?
- Is the back worth looking at? Guests turn furniture round.
- Do things rest on something? No floating parts, no legs through the floor.
- Seats: is every guest on a cushion, with the back behind them and the arms beside them, in all four turns?
- Is it calm? A few clear details. If a detail cannot be seen in `beside.png`, take it out.

## 5. Measures

- One tile is 1 unit. The front looks towards **-Y**, the floor is z = 0, and the piece is centred on its tiles: a 2 by 1 piece runs from x -1 to 1 and y -0.5 to 0.5.
- `piece.json`: `tiles` is width and depth; `height` counts in steps of the game, and one step is **0.8165** units. For a seat it is the top of the cushion, 0.6 to 0.75 for sofas and chairs. For a table it is the top. For anything else it is the whole height (z divided by 0.8165). `states` is 2 for something that switches on and off.
- Guests sit in the **middle of each tile**. Keep a full cushion there. Arms are at most 0.15 wide and stand at the outer ends.
  | top of the piece, z | 0.45 | 0.53 | 0.61 | 0.82 | 1.22 | 1.63 |
  |---|---|---|---|---|---|---|
  | `height` | 0.55 | 0.65 | 0.75 | 1 | 1.5 | 2 |

- A seated guest is about 1.3 units tall from the cushion. A sofa's back ends near z 1.1, a table near 0.6, a floor lamp near 1.6.
- What stands between us and a guest is put in front by itself. If the workshop gets one wrong, `front=True` puts that part in front of the guest in **every** turn, and `Item.cur.never.add(part)` keeps it behind in every turn. For one turn only: `front=Item.cur.away` is true when we see the piece from behind.
- Keep `make(state)` free of chance: use `random.Random(3)`, so that every turn shows the same piece.

## 6. The parts box

From `kit`: `mat` (a material), `box`, `slab`, `disc`, `ball`, `lathe` (anything turned), `tube`, `extrude` (any outline), `outline`, `ringline` (a moulding), `leg`, `pad` (stuffed cushions with piping, buttons, seams, stitching), `soft`, `shell` and `plan` (rounded backs), `bowl`, `blade`, `leaves`, `glow`, `bring` (a `.glb` or `.blend` made by hand).
From `parts`: `loop`, `limb`, `cabriole`, `oval` (a broad leaf), `cloud`, `peony`, `blossom`, `bricks`, `rim`, `curve`, `egg`.

The ones you need most. Measures are in tiles, colours are materials, `rx ry rz` turn a part in radians:

```python
box(w,d,h, x,y,z, m, r=.03)            # z is the UNDERSIDE; r rounds the edges
slab(w,d,h, rad, x,y,z, m, edge=.03)   # a box with round corners seen from above; z is the underside
disc(r,h, x,y,z, m)                    # z is the underside
ball(r, x,y,z, m)                      # z is the MIDDLE; so it is for egg(rx,ry,rz, x,y,z, m)
lathe([(radius,height),...], x,y,z, m) # a profile turned round, from the bottom up
tube([(x,y,z),...], r, m, closed=False)
extrude([(x,y),...], h, x,y,z, m)      # any flat outline made h thick, upwards from z
extrude(P,h, x,y,z, m, rx=pi/2)        # the same standing up, facing front: y is its back, h grows towards us
extrude(P,h, x,y,z, m, rx=pi/2,rz=pi/2)# the same facing sideways
ringline(outline(w,h,rad), r, m, x,y,z)# a round moulding along an outline; same rx and rz
pad(w,d,t, rad, x,y,z, m, piping=m2, buttons=[(x,y)], stitch=m3)   # a cushion, t thick
glow(x,y,z, radius, '#ffbe68', .42)    # light in the air
```

For the others, read the function's own lines in `workshop/kit.py` or `workshop/parts.py` first. You may also write your own Blender materials and shapes in `design.py`; the aquarium does.

In `mat(name, colour, roughness, metal)`: `bump` is grain, `scale` how fine it is, `vary` uneven colour, `coat` a layer of lacquer, `sheen` a cloth's soft edge, `trans` from 0 to 1 how much you see through it (thin glass .96, milky glass .5), `emit` light of its own (from .5 up the colour itself turns lighter; any `emit` takes away the dark creases).

Materials that work well:

```python
mat('cloth','#d4643f',.55,bump=.16,scale=70,vary=.05,sheen=.2)   # cloth, velvet
mat('leather','#7a2f24',.36,bump=.10,scale=110,coat=.45)
mat('wood','#5a2f1f',.28,coat=.8,vary=.2,scale=30)               # polished wood
mat('brass','#dca04c',.26,1)                                     # metal: the last 1
mat('glazed','#e9b44c',.16,coat=1)                               # porcelain, lacquer
mat('marble','#efe9e2',.16,kind='marble',color2='#b9aca2',coat=.9)
mat('glass','#bfe3ea',.08,coat=1,trans=.5)
mat('lit','#ffb760',.6,emit=.95)                                 # a lit shade; a bulb takes emit=3
```

## 7. What the hotel refuses

- Brands, logos, characters, film or game props, NFT art, or anybody else's design.
- A copy or a recolour of the hotel's furniture. The six pieces in `look/ours` are there to compare with, nothing else.
- Pictures made by an image model, on the piece or as the piece.
- Nudity, hate, real people, party politics, alcohol or gambling brands.
- A `design.py` that does more than build the piece: no network, no other files, no other programs.
