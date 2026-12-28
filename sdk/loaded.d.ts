/** Loaded Studio SDK v1. In game.js use the global Loaded object.
 * Subscribe at file scope. "start" is sent after all assets finish loading.
 */
type Tile = {x:number;y:number}
type StudioObject = Tile & {
  id:string; kind:string; name:string; rot:0|2|4|6; on?:boolean
  trigger?:{when:'enter'|'interact';say?:string;once?:boolean;points?:number;needs?:number;win?:boolean;switch?:string;warp?:Tile}
  model?:string; width?:number; depth?:number; height?:number; solid?:boolean; seatHeight?:number
}
interface StudioEvents {
  start:{mode:'room'|'sprint'|'collect'|'custom';player:Tile}
  enter:Tile & {object:StudioObject|null}
  interact:{player:Tile;object:StudioObject}
  keydown:{key:string}
  keyup:{key:string}
  tick:{dt:number;elapsed:number}
  finish:{score:number;elapsed:number;outcome:'won'|'timeout'}
}
declare const Loaded:{
  on<K extends keyof StudioEvents>(event:K,callback:(value:StudioEvents[K])=>void):()=>void
  objects():StudioObject[]
  state():{player:Tile;score:number;remaining:number;elapsed:number;seconds:number}
  say(text:string):void
  addScore(points:number):void
  light(id:string,on:boolean):boolean
  teleport(x:number,y:number):boolean
  walk(x:number,y:number):boolean
  finish(message?:string):void
}
