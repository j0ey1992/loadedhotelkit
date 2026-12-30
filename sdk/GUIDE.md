# Loaded Studio creator guide

## Open your project

Extract the whole Creator Kit. Start in the folder containing `world.json` and `game.js`. Choose **Start with Codex** or **Start with Claude Code**. The official CLI handles sign-in for your own eligible subscription. For a terminal, use Node.js 22.18 or newer and run `node sdk/loaded.mjs start codex` or `node sdk/loaded.mjs start claude`. You can also open the project folder in your own coding tool. AGENTS.md and CLAUDE.md explain the workflow. No plugin or API key is required.

Give the tool a goal you can test. For example, “Turn the workshop into a sunset race. Add three checkpoints, a finish on the roof and a chair in the viewing area. Let me play as Skipper. Test it and package it for review.”

Use the trusted kit from [Loaded Studio](https://loadedhotel.com/studio). Import another creator's `.loaded` project through Studio or with your own copy of the CLI. Never run executable files or terminal commands supplied by strangers. The CLI has all its dependencies bundled.

## Build and play

Run the following commands from your project folder.

| After `node sdk/loaded.mjs` | What happens |
| --- | --- |
| `status` | Check for Blender and the two official coding tools |
| `init sprint ../my-course "Sky Run"` | Create a separate project in a new or empty directory |
| `import file.loaded ../my-copy` | Make an editable local copy of a project |
| `catalog` | List stock props, dimensions, finishes, lighting and collision data |
| `inspect` | See the world, revision, stable object IDs and referenced models |
| `patch changes.json` | Validate changes together and update world.json |
| `check` | Check the layout, models, syntax and build size |
| `test` | Simulate the built-in route to the goal, crystals, seat or accessible tile |
| `model beacon` | Create source/beacon.blend if missing and export assets/beacon.glb in Blender |
| `blender velvet` | Open an editable source with the Send to Studio control |
| `avatar skipper` | Play as assets/skipper.glb. Use `avatar off` to return to the default |
| `preview --open` | Open a local player with the same rules engine as the review page |
| `package --open` | Write a .loaded file and open the submission page. You decide whether to upload |
| `share` | Save an editable copy for another creator |
| `build` | Export a standalone browser ZIP for a trusted local game |
| `draft` | Export a legacy data-only layout limited to stock items and native rules |

Templates include `workshop`, `character`, `furniture`, `club`, `lounge`, `sprint`, `collect`, `custom` and `blank`. Each export goes into a new directory under `builds`. Play by clicking a tile, using WASD or the arrow keys, or touching the floor. Click objects to interact. Press R to restart. Try your own game all the way through. The route test cannot check custom logic.

## World format

Use the generated world as the complete example. The format is `loaded-studio/1`. The title has up to 64 characters, description 240 and slug 48 lowercase letters, digits and single separating hyphens, starting with a letter. The editable floor is an array of 5–64 strings in `rows`. Each row has the same width, 5–64 characters. A digit is a floor level. Use `x` for air. Include at least 12 tiles. X grows down-right, Y down-left, height up. One tile projects to 64 × 32 pixels and each level rises 32 pixels. Cardinal neighbours with up to one level of difference connect.

Choose `midnight`, `sunset`, `honey` or `coast` for palette. Pick `panel`, `marble`, `plank`, `grid`, `checker` or `stone` for surface. Set skyline true or false. `shell` names the painted walls and floor (`assets/room.glb`), which replace palette, surface and skyline. Set seconds between 15 and 900 and crystal points between 1 and 1000. In `room` there is no time limit. In `sprint` reach any finish for 100 points. In `collect` take each crystal once. The `custom` mode uses JavaScript to decide the outcome. A hazard resets position to the last checkpoint or spawn.

Each of the 320 possible objects needs a unique lowercase id, kind, display name, integer x and y, and rot of 0, 2, 4 or 6. The position is the minimum X and Y of its footprint. Rotation 2 or 6 swaps width and depth. A piece needs clear level tiles. Leave space to reach seats. Lights can use `on`. Keep exactly one spawn. For a native draft keep it on an edge with a free tile just inside. The native game compiler supports up to 32 crystals and 8 checkpoints.

To change only part of a world, put fields and optional ordered edits in changes.json. All edits apply together. Use `place`, `move`, `rotate`, `remove`, `spawn`, `paint` or `clear`. Clear keeps the spawn. Paint uses level -1 to remove a tile. Move, rotate and remove refer to an existing ID.

```json
{
  "palette": "sunset",
  "surface": "marble",
  "edits": [
    {"op":"place","kind":"blue","id":"high-score","x":2,"y":1,"rot":4},
    {"op":"place","kind":"palm","x":1,"y":1},
    {"op":"rotate","id":"high-score","rot":2}
  ]
}
```

## Actions and chat

Object actions also work in chat drafts. Use the `action` edit with an existing object ID or supply a trigger on a `place` edit. Set trigger to null on an action edit to remove it.

```json
{
  "edits": [
    {"op":"action","id":"arcade-1","trigger":{"when":"interact","points":10,"say":"Secret key found","once":true}},
    {"op":"action","id":"jukebox-1","trigger":{"when":"interact","needs":10,"win":true,"say":"You unlocked the roof!"}}
  ]
}
```

Use `interact` for clicks or `enter` when stepping onto a walkable piece or seat. An action can show a message (`say`), award or deduct points (`points`), require a minimum score (`needs`), toggle a light by ID (`switch`), move the player to a clear tile (`warp` with x and y), run just once (`once`) or win (`win`). Built-in movement and objective rules run first. Use a social room for an untimed puzzle. A route test does not solve custom logic.

To create in chat, connect `https://loadedhotel.com/api/loaded-studio/mcp` as a no-auth custom connector in ChatGPT or Claude. Ask for a draft, play the returned link and save a .loaded file. Use Studio's Copy design link to edit a stock design in chat. The design and messages are visible to anyone with the link. Keep private work, custom scripts and local models in the project folder.

## Game scripts

Set `category` to `game` and `mode` to `custom` for a scripted game. Subscribe to events in game.js at file scope. The Studio player runs ordinary synchronous JavaScript in a separate WebAssembly runtime with time, memory and command limits. The available interface is `Loaded`. There is no DOM, canvas, file access, network, imports or browser timer service. Use `tick` for elapsed time. Keep handlers short. See sdk/loaded.d.ts for callback data and types.

Place an arcade cabinet and a light, then try this in game.js.

```js
const light = Loaded.objects().find(o => o.kind === "light")
Loaded.on("start", () => Loaded.say("Find the arcade cabinet"))
Loaded.on("interact", ({object}) => {
  if (object.kind !== "arcade") return
  if (light) Loaded.light(light.id, true)
  Loaded.addScore(100)
  Loaded.finish("Power restored!")
})
```

Use Loaded.walk and Loaded.teleport to move to accessible coordinates. Loaded.state reports time and score. Local play is unranked. An exported standalone ZIP is a separate browser build. Only open a ZIP if you trust its source.

### Moving things

A game is not limited to walking over tiles. `Loaded.add` brings something in at any point, `Loaded.move` moves it at once or glides it there, `Loaded.remove` takes it away. It can be a model of your own, a stock piece or a simple shape. Everything has a height, a shadow on the floor and its own place in front of or behind the furniture.

Put models that are not in the room at the start in `stock` on the world: the same fields as `objects`, up to 40. Their x and y are ignored. Add as many copies of one piece as you need, up to 240 things at a time.

```js
let v={x:3,y:0,z:0}, y=9, speed=0, aim=0
Loaded.on("start",()=>{
  Loaded.control({walk:false,pointer:true})          // the game gets presses and drags, the player stands still
  Loaded.camera({x:3,y:5,near:1.6})
  Loaded.add("ball","ball",{x:3,y:9,color:"#e0b34a"})
})
Loaded.on("drag",t=>{aim=t.sx;Loaded.move("ball",{x:3+aim})})
Loaded.on("release",()=>{speed=7;Loaded.sound("roll")})
Loaded.on("tick",({dt})=>{                            // about sixty times a second: your own movement and collisions
  if(!speed)return
  y-=speed*dt
  Loaded.move("ball",{y,tilt:-y*200})
})
```

Keep positions in your own variables and send them with `move`. Use the timed form for anything that is only for show: a falling lamp, a jumping word, a door. `Loaded.camera({follow:"sled",across:9})` rides along with about nine tiles from left to right, on a phone and on a computer; `Loaded.state().screen` tells how large the picture is. `Loaded.player({hidden:true})` takes the player away while they are a sled, a car or a ball, and `Loaded.player({x,y,z,dir})` carries them. Send it on every tick and the legs walk by themselves; above the floor they hang still. `Loaded.show("big","3")` puts a large word in the middle, `Loaded.sound` plays one of the built-in sounds. A `spark` with a short `life` is a particle. The names and limits are in sdk/loaded.d.ts.

**Winning and losing.** `Loaded.finish("All pistes ready!")` ends the round as won, `Loaded.lose("The avalanche got you")` as lost, each with your own words. When the clock of the world runs out it is lost too, with "Time's up"; call `Loaded.lose` yourself a moment earlier if you want other words. Large words and keys leave the screen by themselves.

**Where things stand.** x and y of a thing you add are its middle for the simple shapes and the hotel's people. A model or stock piece stands on its corner tile, the one with the smallest x and y, just as in `objects`: a piece of 2 by 2 at x 3, y 5 covers 3 to 5 and 5 to 7. A model is centred and made to fit the width, depth and height you gave, so give the sizes of the real model or it changes size: a height that is too small shrinks the whole piece. `loaded.py model` prints the right ones. What has the larger x+y is drawn in front; there is no other layer setting, so split a large thing you can walk behind into parts.

**Opening fast.** The first time somebody opens your game, their own phone paints every model from every side the game needs; after that their browser keeps the pictures. So a game opens fast when a model has few materials (parts of the same material are joined by the hotel: three to twelve materials is plenty, glass counts for every part) and when `rot` is a plain number, such as `rot:4`, wherever a piece never turns. As soon as the script works out a `rot`, all four sides of every piece in `stock` are painted before the start. `loaded.mjs test` says `slowStart` when it becomes too much.

**Steering smoothly.** A model has four sides, `rot` 0, 2, 4 and 6. A car, sled or boat that turns smoothly needs more: export the same model two or four times, turned by 45 or by 22.5, 45 and 67.5 degrees around its middle, put them all in `stock` with the same square width and depth, and show the one that fits the angle:

```js
const turned=["car-0","car-22","car-45","car-67"]
let now=""
function show(x,y,angle){                                // angle in degrees, clockwise from above
  const n=Math.round(((angle%360)+360)%360/22.5)%16,id=turned[n%4]
  if(id!==now){Loaded.remove("car");Loaded.add("car",id,{x,y,rot:0});now=id}
  Loaded.move("car",{x,y,rot:[0,2,4,6][n>>2]})
}
```

Look at it once from all sixteen sides with start/look.mjs: which way your model faces decides the order of the four.

**Slopes.** `rows` knows whole steps only. For a smooth hill paint it in the room picture, keep `rows` flat there and give things their own `z` from a formula of yours. Shadows then fall on the flat floor: use `shadow:false` and put a dark `disc` under them.

Every handler has about ten milliseconds. Compare each pair of moving things yourself: with fewer than a hundred that is easily fast enough.

**What the player sees.** A room that is too large for the screen does not shrink: the camera walks along with the player, at the size people have in the hotel. That is nearly always so on a phone. Anything they must see or press has to be near them, or on screen with `Loaded.show` and `Loaded.control`, or you move the camera there. `"view":"whole"` on the world keeps the whole room in the picture instead; choose it only for a small board where everything matters at once.

**Keys on the screen.** `Loaded.buttons([{id:"left",text:"◀",side:"left"},{id:"right",text:"▶",side:"left"},{id:"jump",text:"Jump",side:"right"}])` puts large keys at the bottom, on phones and computers. `Loaded.on("button",({id,down})=>…)` hears them. Use the same function for the key and for the keyboard, so both always do the same. Everything that needs the keyboard needs these too.

**Remembering.** `Loaded.save({level:3,coins:120})` keeps up to 8000 letters for the person who plays; `Loaded.saved()` gives it back the next time, or null. With this a game can go on for days: levels, a collection, a house that grows. Check what comes back, because an older version of your game may have saved it. When a round ends the hotel shows the best scores of the week by itself, so give points that say something about how well somebody played.

### Playing together

```js
Loaded.on("start",()=>Loaded.together({most:6}))          // a table for up to six; the next people get a new one
Loaded.on("people",({people})=>{ /* somebody came or left */ })
Loaded.on("message",({from,data})=>{ if(data.go)begin(data.seed) })
Loaded.share({points:12,out:false})                       // the others see this in people()
Loaded.send({hit:"p3"})                                   // once, to all the others
const me=Loaded.people().find(p=>p.you)                   // {id,name,you,host,x,y,state}
```

The hotel draws the others and moves them; they walk through each other. Everything else is yours: each player's game runs on their own computer, and hears from the others about five times a second, a quarter of a second late.

- **One decides.** Whatever must be the same for all (when it starts, where something falls, who has won) is decided by the `host` and sent. Send the plan ahead, not the moment: `{tiles:[[3,4],[7,2]],in:3}`, or one number as a seed from which every game works out the same round. Chance that each game throws for itself differs for everybody.
- **You judge yourself.** Whether you were hit, fell or scored is decided by your own game, which is never late for you, and then shared.
- **People leave.** When the host leaves, the next one is host and must be able to go on: keep the state of the round in what everybody knows. Somebody who comes in the middle watches until the next round; or the host closes the table with `Loaded.together({open:false})` and opens it again after.
- **Alone it must be fun too.** Often nobody else is there. Start with one person, or let figures of your own play along, and let others drop in.
- Put anything in the room that belongs to one player at their place with `Loaded.add`, and show every player's points where all can see them.
- Try it: `node start/look.mjs out.png --two` opens two players side by side in one picture (clicks go to the one you click). Play a whole round with both.

### The hotel's own people

Whoever plays walks around as themselves in the hotel. While you make it, you are a Lion; `"guest":"cub"` on the world lets you try another: `lion`, `lioness`, `dark-lion`, `cub`, `rook` or `sola`.

The same six can be in your game or room: a barman, a rival, somebody waiting for help, a crowd. Name them once on the world, `"people":["lioness","rook"]`, then bring them in like anything else. They turn the right way and walk by themselves when they are moved.

```js
Loaded.on("start",()=>{
  Loaded.add("host","lioness",{x:4,y:3,dir:4,pose:"wave"})
  Loaded.add("rival","rook",{x:1,y:6})
  Loaded.move("rival",{x:7,y:6},3)                     // walks there in three seconds, then "arrived"
})
```

`dir` is 0 to 7, an eighth of a turn each; 2 and 4 face us. `pose` is `stand`, `walk`, `sit`, `wave`, `dance`, or `""` to leave it to them. They are never real players: do not give them names of people or make them look like guests who are online.

## Characters and furniture

Use Blender 4.3 or newer for editing. Each character or piece has a file in `assets` and can have an editable Blender scene in `source`. Open `node sdk/loaded.mjs blender skipper` or `node sdk/loaded.mjs blender velvet` in the workshop. The first edit creates the .blend from its GLB. Use **Send to Studio** in Blender or save the .blend and run `node sdk/loaded.mjs model velvet`. The original Python models are in `sdk/examples.py`. Copy any source you want to change into your own project files.

For a character, set `"avatar":"skipper"` on the world to select assets/skipper.glb. It replaces the local player in this creation. A static character works. For animated walks and sitting, use separate objects with the same joint origins and names as the Skipper example, including LS_Hip_L, LS_Knee_L and LS_Shoulder_L and the matching _R parts. The kit poses those groups for each direction.

Add a piece to the `objects` array using a free tile. Width and depth are each 1–8 tiles. Height is 0.1–10 levels. Use `solid:true` on seats and set the sitting surface in levels with `seatHeight`. Omit seatHeight for a regular prop. The velvet chair uses separate LS_SeatLeft, LS_SeatRight and LS_SeatBack groups for the seat layers. Check the empty and occupied result from all four sides.

```json
{"id":"velvet-2","name":"Reading chair","kind":"model","model":"velvet","x":2,"y":2,"rot":4,"width":1,"depth":1,"height":1.5,"seatHeight":0.56,"solid":true}
```

Keep floor contact at Z = 0 and use one Blender unit per tile. Export binary glTF 2 with embedded PNG or JPEG textures and applied modifiers. Remove external references, mesh compression, rigs and animation tracks. Materials: colour, metal, roughness, normal map, glow, transparency and pictures. Clear coat, sheen and glass that lets light through are refused. The renderer uses four orthographic views. Each GLB can be up to 12 MiB and together the referenced models can be up to 20 MiB. Game scripts have a 256 KiB limit. Static builds are limited to 32 MiB.

## Submit for review

Set `category` on the world or choose it once with `node sdk/loaded.mjs package character`. The package command prints a path to a file of up to 30 MiB and a review link. Only the world, game.js and referenced GLBs travel together. Anyone who can play a published project may see this data, including any embedded metadata. Keep private details out. Blender sources, briefs, chat history, credentials, the SDK and unrelated files stay on your computer.

| Category | After approval |
| --- | --- |
| `room` | Open a shared hotel room. Use room mode. |
| `game` | Play a native multiplayer sprint or crystal hunt with the stock script and no custom triggers. A custom script or action opens in the individual Studio player with a shared hotel lobby. |
| `character` | Play as your character in a showcase. Use room mode and set avatar. |
| `furniture` | Try your original model in a showcase. Use room mode and include a placed model. |

Include the same models in any rooms or games you author. Shared rooms preserve hotel identities. A showcase does not change anyone’s account, wardrobe, inventory or shop listings.

What works in a shared room: what furniture says when somebody clicks it or steps on it (`trigger` with `say`), and the room's own game.js with everything it adds and moves. Points, winning, `Loaded.walk` and `Loaded.teleport` belong to games and do nothing there.

Sign in with a saved hotel account at [Loaded Studio](https://loadedhotel.com/studio#submit). Choose your .loaded file, play the preview, confirm the rights to all included content and send for approval. Follow **My submissions** for feedback. For changes, edit the original project, test it and package it again.

Find approved projects in **Rooms → By players → Loaded Studio**. Inside a shared Studio room, use **Play in Loaded Studio** in the room menu for the playable version.
