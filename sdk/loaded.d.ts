/** Loaded Studio SDK v1. In game.js use the global Loaded object.
 * Subscribe at file scope. "start" is sent after all assets finish loading.
 */
type Tile = {x:number;y:number}
type StudioObject = Tile & {
  id:string; kind:string; name:string; rot:0|2|4|6; on?:boolean
  trigger?:{when:'enter'|'interact';say?:string;once?:boolean;points?:number;needs?:number;win?:boolean;switch?:string;warp?:Tile}
  model?:string; width?:number; depth?:number; height?:number; solid?:boolean; seatHeight?:number
}
type Touch={x:number;y:number;sx:number;sy:number}
/** x and y are tiles and may be fractions. z is height in levels. tilt is degrees, turning around its foot on the screen. */
type Person='lion'|'lioness'|'dark-lion'|'cub'|'rook'|'sola'
type Look={dir?:number;pose?:''|'stand'|'walk'|'sit'|'wave'|'dance';x?:number;y?:number;z?:number;scale?:number;tilt?:number;alpha?:number;rot?:0|2|4|6
  color?:string;text?:string;on?:boolean;shadow?:boolean;
  /** Disappears by itself after this many seconds. */ life?:number}
type Ease='line'|'in'|'out'|'both'|'bounce'
type Sound='tap'|'tick'|'coin'|'jump'|'land'|'hit'|'pins'|'roll'|'slide'|'whoosh'|'pop'|'splash'|'zap'|'go'|'win'|'lose'
/** Somebody at the table. host: exactly one person, who decides what must be the same for everybody. state: what their game shared last. */
type Partner={id:string;name:string;you:boolean;host:boolean;x:number;y:number;state:any}
interface StudioEvents {
  start:{mode:'room'|'sprint'|'collect'|'custom';player:Tile}
  enter:Tile & {object:StudioObject|null}
  interact:{player:Tile;object:StudioObject}
  keydown:{key:string}
  keyup:{key:string}
  tick:{dt:number;elapsed:number}
  finish:{score:number;elapsed:number;outcome:'won'|'timeout'|'lost'}
  /** A timed move of this thing is done. */
  arrived:{id:string}
  /** Only after Loaded.control({pointer:true}). x and y: the spot on the floor, between tiles too. sx and sy: on the screen, -1 to 1. */
  press:Touch; drag:Touch; release:Touch
  /** A key made with Loaded.buttons was pressed (down) or let go. */
  button:{id:string;down:boolean}
  /** Somebody came to the table or left, or the host changed. */
  people:{people:Partner[]}
  /** Another player's game sent this with Loaded.send. */
  message:{from:string;data:any}
}
declare const Loaded:{
  on<K extends keyof StudioEvents>(event:K,callback:(value:StudioEvents[K])=>void):()=>void
  objects():StudioObject[]
  state():{player:Tile;score:number;/** Seconds left. In the mode collect: crystals left. */ remaining:number;/** Seconds played. */ elapsed:number;/** Seconds left. */ seconds:number;/** The size of the picture the player has, in pixels. */ screen:{width:number;height:number}}
  say(text:string):void
  addScore(points:number):void
  light(id:string,on:boolean):boolean
  teleport(x:number,y:number):boolean
  walk(x:number,y:number):boolean
  /** The round is won. */
  finish(message?:string):void
  /** The round is lost: your own words on the result, for example 'The avalanche got you'. */
  lose(message?:string):void
  /** Brings something in. what: the id of an object or stock piece of the world, or 'ball','disc','ring','spark','beam','text'. Up to 240 at a time. */
  add(id:string,what:string,look?:Look):void
  /** At once, or gliding there in some seconds (then 'arrived' comes). */
  move(id:string,look:Look,seconds?:number,ease?:Ease):void
  remove(id:string):void
  clear():void
  where(id:string):{x:number;y:number;z:number;scale:number;tilt:number;alpha:number;moving:boolean}|null
  /** Takes an object of the room away (its tiles become free), or puts it back with false. */
  hide(id:string,hidden?:boolean):void
  /** across: about how many tiles you see from left to right, the same on a phone and a computer (3 to 64). near instead: 1 is the whole room, 2 twice as close,
   *  so one value looks different in every room and on every screen. follow: a thing, or 'player'. null: back to the whole room. */
  camera(look:{x?:number;y?:number;z?:number;near?:number;across?:number;follow?:string}|null,seconds?:number):void
  /** Hide the player, change the walking speed, or put the body anywhere (x,y,z; undefined gives it back to its tile). dir 0 to 7. */
  player(look:{hidden?:boolean;speed?:number;x?:number;y?:number;z?:number;dir?:number}):void
  /** walk false: tiles and keys no longer move the player. pointer true: presses and drags come to your game. */
  control(how:{walk?:boolean;pointer?:boolean}):void
  /** Text on the screen: a large word in the middle, or a small one at a side. Empty text takes it away. */
  show(where:'big'|'left'|'right'|'low',text?:string):void
  /** Up to six large keys at the bottom of the screen, for thumbs and the mouse. An empty list takes them away. text: a sign such as ◀ ▲ ● or a short word. */
  buttons(list:{id:string;text:string;name?:string;side?:'left'|'right'}[]):void
  /** Remembers this for the person who plays, until the next time: up to 8000 letters as JSON. The last one counts. */
  save(value:unknown):boolean
  /** What was saved the last time, or null. */
  saved():any
  /** Play with others, 2 to 12 at a table. They walk around by themselves, in their own clothes. The host can close the table for newcomers. */
  together(how?:{most?:number;open?:boolean}):void
  /** Everybody at the table, you as well. */
  people():Partner[]
  /** What the others may know about you: points, health, ready or not. Up to 1200 letters. The last one counts. */
  share(state:any):void
  /** One message to all the others, up to 600 letters. */
  send(data:any):void
  sound(what:Sound,pitch?:number,loud?:number):void
}
