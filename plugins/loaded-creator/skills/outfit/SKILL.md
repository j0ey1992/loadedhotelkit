---
name: outfit
description: Make clothes for My look in Loaded Hotel (tops, bottoms, shoes, hats, glasses and jewellery) on the hotel's real 3D character. Use when somebody wants an outfit, a jacket, a costume, a hat or shoes for their hotel character.
---

# Clothes for My look

You cut clothes for the hotel's own Lion, on his real body with his real joints and moves. What you make is worn in the hotel exactly as you see it here. Rook and Sola, the hotel's two Humans, stand on the same joints and wear it too, without extra work; a closed hat leaves a long ponytail showing at the back. The Lioness and the Cub have bodies of their own: see For whom. `level.jpg`: above a jacket made with this workshop, below one of the hotel's own. That is the level.

`F=plugins/loaded-creator/skills/outfit/workshop/outfit.py` and `L=plugins/loaded-creator/skills/furniture/workshop/loaded.py`

1. `python $L start` once (fetches Blender). `python $L run $F new <name>` makes `outfits/<name>` from the example. Read its `design.py` and the top of `workshop/tailor.py`: all the tools are there.
2. Settle the idea in one sentence first: who wears this, and what do you remember it by? One garment per outfit file, in one slot: `top`, `bottoms`, `shoes`, `hat` or `accessory`. A set is several outfits that share colours and details.
3. Write your own `design.py`. Do not keep the example's colours, buttons or lapels.
4. `python $L run $F draft <name>` shows front and back in seconds. Open the picture, improve, repeat. Expect at least five rounds.
5. `python $L run $F show <name>` shows eight sides, all moves, and the hotel's own clothes beside yours. Repair what it reports. Then look for yourself, very closely: cut the picture up and enlarge it.
6. `python $L run $F pack <name>` writes `send/<name>.zip`. First set `own_work` to true in `outfit.json`, only if it is.
7. In the cloud: commit and push `send/` after the first good `draft` and after every `show`: the hotel's page shows those pictures, and its Send button takes the packed ones. Otherwise: give them the ZIP and this address, **https://loadedhotel.com/creators/send**.

## For whom

Ask first who will wear it. `"for"` in `outfit.json` says whose body you cut on: `lion` (also Rook and Sola), `lioness` or `cub`. One package fits one body. For the same idea on another body make a second outfit and measure again: nothing carries over by scaling.

- `examples/` also holds a whole set for the Lioness (`promenade-…`: trousers, boots, straw hat) and for the Cub (`harbour-…`: shorts, wellies, bobble hat). Read the one nearest to your idea.
- Start from the example on that body: `new <name>` for the Lion, `new <name> conservatory` for the Lioness, `new <name> puddle` for the Cub.
- Take heights from `k.at` and look where things land in `draft`. The numbers of the Lion are wrong on both.
- The Lioness is slim and holds her arms close to her waist. The Cub is small under a very large head: collars, hoods and shoulder pieces hardly show, so put the idea in the front, the sleeves and the hem. His eyes are missing here, the hotel draws them.
- Hats: the hotel looks down from above, so a brim that is fine from the front hides the eyes in the room. Keep it narrow in front or tilt it up and back, and stay under the height that `show` names; above it the hotel cuts it off. A closed hat for the Cub hides his `Crest`.
- Coats, dresses and skirts: `k.skirt` makes one that hangs from the waist and swings with both legs. Sew hems, pockets and buttons on it with `hem`, `seam` and `patch`, then they move with it. Do not make a skirt from the legs with `flare`: it splits like trousers.
- What each body has, for `hides`: the Lioness `Torso, Upper arms, Forearms, Neck, Palm shorts, Legs, Ankles, Court trainers`; the Cub `Torso, Upper arms, Forearms, Neck, Legs, Ankles, Paws`.

`outfit.json`: `slot`, `for`, and `hides`: which parts of him the garment covers completely, so they are not drawn. For a top with long sleeves: `Resort jacket, Torso, Upper arms, Forearms, Cuffs`. With short sleeves leave out `Forearms` and `Cuffs`. Bottoms: `Palm shorts, Belt`, and `Legs` when they are long. Leave `Ankles`, and with short trousers `Legs` too: sitting down pulls the cloth up, and then the feet float or the legs are hollow. Look at both Sit pictures for that. Shoes: `Court trainers`. A long jacket may also hide `Belt`. Something bare that you hide leaves a hole, so hide only what is covered. `"with":["<other outfit>"]` shows pieces of a set together; each is still packed by itself.

## What makes clothes good here

- **A shape of its own.** Seen as a black shadow it must differ from a plain shirt: a wide collar, a cape, a long coat, big cuffs, a hood. Use `flare` and several layers.
- **He is drawn about 130 pixels high.** Buttons under 1 cm and lines under 2.5 mm vanish. Few, large, clear details, each in the right place, beat many small ones.
- **Two or three colours, one of them light or metal**, and a clear difference between them. Different materials: wool, leather, silk, metal.
- **Tailoring.** Lapels or a collar, an opening with buttons or a zip, cuffs, pockets, a hem, seams on the back. The back is seen as often as the front.
- **Room to move.** Look at sitting, waving and dancing: nothing comes through, no sleeve collapses, no hard part floats. Hard parts at the shoulder follow the cloth, hats go on `bone='Head'`.
- His mane covers the shoulders and the neck down to about z .80. Details there are not seen.
- No brands, no clubs, no film characters, no printed words from others.
