---
name: character
description: Make a whole new 3D character for Loaded Hotel, with its own body, head, clothes and face, that walks, sits, waves and dances like the hotel's own. Use when somebody wants a character, a creature, a mascot or a person of their own to be in the hotel.
---

# A character of your own

You sculpt a whole figure round the joints of the hotel's Lion. So it can walk, run, sit, wave and dance from the first minute, and its maker walks through the hotel as this character. `level.jpg` shows one made with this workshop, in the hotel. That is the level.

`F=plugins/loaded-creator/skills/outfit/workshop/outfit.py` and `L=plugins/loaded-creator/skills/furniture/workshop/loaded.py`

1. `python $L start` once (fetches Blender). `python $L run $F new <name> night-owl` makes `outfits/<name>` from the example. Read its `design.py` from start to end, and the top of `skills/outfit/workshop/tailor.py`: all the tools are there.
2. Settle the character in two sentences first: who is this, and what do you remember them by? Draw the outline in words: what is large, what is small, what sticks out.
3. Write your own `design.py`, in this order: body, hands and feet, head, eyes, then clothes, then the one thing people remember. **Do not keep the example's body, colours, feathers or waistcoat.** An owl in other colours is refused.
4. `python $L run $F draft <name>` shows front and back in half a minute. Open it, improve, repeat. Expect at least eight rounds; the first three only for the outline.
5. `python $L run $F show <name>` shows eight sides, all moves, and the hotel's Lion beside yours. Repair what it reports. Then cut the picture up, enlarge it, and look at the face, the armpits, the hips while sitting, and the back.
6. `python $L run $F pack <name>` writes `send/<name>.zip`. First set `own_work` to true in `outfit.json`, only if it is.
7. In the cloud: commit and push `send/` and `outfits/` after the first good `draft` and after every `show`. The hotel's page shows those pictures. Otherwise: give them the ZIP and this address, **https://loadedhotel.com/creators/send**.

`outfit.json` has `"slot":"body"` and `"hides":[]`. The figure stands with its feet on z 0, is .95 to 1.5 high (the Lion is 1.2) and stays within .62 to each side. At most 120,000 triangles, 20 colours, 6 MB. More than one skin with `flesh` is fine; the main body is the one without `bone`.

## The joints decide the pose, you decide the shape

The arms hang a little away from the body: shoulder (-.026, .193, .766), elbow (-.022, .285, .591), wrist (.016, .319, .473). Hip (0, .091, .421), knee (-.021, .101, .240), ankle (-.040, .115, .082), toes at (.053, .150, .026). The head turns round (0, 0, .907). x is forward, y to the side, z up. A limb has to follow these lines, but may be as thick, thin, furred or armoured as you like. A short-legged figure gets low trousers or a long belly over the same hips; it never gets other joints. A tail follows Tail1 to Tail5, from (-.085, 0, .50) back and down to (-.335, -.02, .308).

## What makes a character good here

- **An outline nobody else has.** Fill the picture with black in your mind: is it still this one? Large head, clear hands and feet, one big shape on top or behind.
- **A living face.** Eyes with an iris, a pupil and a light in them, a lid or a brow that gives a mood: proud, sly, sleepy, kind. Never a blank stare. A mouth, beak or muzzle with its own form. At 130 pixels high the eyes must still be seen, so make them larger than you think.
- **Not a toy.** No bare balls and tubes. Every large surface has something: fur in tufts, feathers, plates, folds, a belt, a seam. The hotel's own characters are cool, a little proud, and well dressed.
- **Dressed.** Clothes cut with `form(parts=[body])` and `cut`, with a hem, a fastening and one metal. Nobody at the hotel wears only skin.
- **Three main colours and a metal**, light against dark where shapes meet: hands against the body, head against the shoulders.
- **It moves.** Look at sitting, waving and dancing. Nothing tears, no hard part floats, no arm sinks into the belly. A wide belly needs arms that start further out in front of it, or a slimmer waist.
- Your own idea. No film, game, brand or club character, and none that looks like one.
