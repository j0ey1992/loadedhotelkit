---
name: game
description: Make a game for Loaded Hotel that is played physically (drive, throw, dodge, catch, build, run) and feels as good as the hotel's own games, from the first idea to a finished round that was really played. Use when somebody wants a game, a level, a race or a challenge.
---

# A game people play twice

`level.jpg` shows six games: the upper two were made with this kit, the lower four are the hotel's own. That is the level: a place with a story, things with weight, and one clear thing to do. `S=plugins/loaded-creator/skills/game`.

## The route

1. **One sentence.** "You are …, you must … before …, and what gets in the way is …" If it has no verb you do with your hands or feet, it is not a game yet. Then name the **twist**: the one thing nobody has seen. In `examples/first-tracks` you drive a snow plough, and the mess is the board: what you have smoothed stays smooth, until a snowball rolls over it.
2. **Feel first.** Copy `parts.js` into `game.js`, add `examples/starter.js`, and it runs: steering for keys, finger and thumb, a countdown, sparks, a camera, stars, saved levels. Then replace the starter with your own game, still with balls, discs and a plain floor. Do not model or paint until this plain version is fun for one minute. They can see and play it at this point: tell them.
3. **Let it play itself.** Set `auto` in `parts.js` to a function that steers like a decent player (the starter has one) and watch it with `start/look.mjs`. It must win level 1 with room to spare, and win level 5. Then set `auto` to do nothing: it must lose. Repair the numbers until both are true. Set `auto` back to null.
4. **Read the example once from start to end:** `examples/first-tracks/game.js`, a finished game of 300 lines. Learn from it how a round is built. Do not take over its idea, its place or its words.
5. **The place.** Painted walls and floor of its own (`loaded.py room`), and models for what moves. The main thing people steer, throw or catch gets the most work: it is on screen all the time.
6. **Three layers**, in this order, each played before the next: something that threatens, something worth a detour, something that changes halfway.
7. **The review below**, with pictures. Then Finish in `AGENTS.md`.

## What makes it good

- **Within three seconds of Go something happens.** Within ten the player has done the main thing once and heard it.
- **Movement has weight.** `glide()` speeds up and slows down; turning costs speed; a hit pushes back. Nothing starts or stops at full speed, nothing jumps from tile to tile.
- **Everything answers.** Every touch, catch, miss and hit has a sound, something to see and, if it is big, a shake. Raise the pitch while a streak goes on. Small things small, big things rare.
- **Danger is announced.** A shadow, a shake, a line on the floor, half a second to two seconds before. The player must be able to say afterwards what they did wrong.
- **There is always a choice:** the safe way or the greedy way. More points for a risk, a short cut that can fail, a boost that runs out.
- **It grows.** Every level changes something you can see, not only the speed: another place opens, two at once, a new thing in the way. At least five levels. `mem.level` keeps where they are.
- **The clock is something you see:** a tide, a train, a gondola on its way up, a candle. Numbers alone do not make anybody hurry.
- **An end worth seeing.** Won: the place shows it (lights go on, people dance, skiers come down). Lost: show what went wrong, close by, then the words.
- **Alive around the edges.** One or two of the hotel's people who watch, wave or need you. Something that moves by itself: smoke, water, flags.
- **Few words.** One sentence at the start, then only `sign()` for what counts. Never explain in text what you can show.

## The review

Take these pictures with `start/look.mjs` and open every one: the opening, ten seconds in, the busiest moment, won, lost, and ten seconds in at `--size 390x800`. Then answer honestly, in your own notes:

| Question | If not |
| --- | --- |
| Cover the words: can you still see what to do? | Make the goal larger, lighter, nearer. |
| Can you find the player at once in the busiest picture? | More light and dark between player and floor; fewer sparks. |
| Next to `level.jpg`, does it look like the same hotel? | Paint again: light with a direction, a floor with a grain, dressed edges. |
| Is a third or more of the picture dark or empty? | Closer camera, `cam.box`, or more at the edges. |
| On a phone: is anything under a thumb or cut off? | `cam.across` 7 to 9 there, keys at the sides. |
| Could somebody win by standing still, or always do the same? | Then there is no game yet. Back to the twist. |
| Did you play one whole round to won and one to lost? | Do it now. |
| Did you press the main thing itself, on its top and at its foot, and fetch a second one? Does everything that looks like it work? | Accept presses near a thing and let people reach it from about 1.6 tiles. Whatever looks like the thing works like the thing. |

Give yourself a mark from 1 to 10 for look and for fun, name the weakest thing, and repair that. Do it at least twice. Below 8 it is not finished, and you say so.
