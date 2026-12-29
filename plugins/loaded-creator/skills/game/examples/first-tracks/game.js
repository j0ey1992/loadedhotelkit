// First Tracks. You drive a snow groomer at night: every piste has to be smooth before the first gondola brings skiers.
// The painted room is the finished piste. Wild snow lies on it as pieces, and goes away under the machine.
const U = .8165                                             // one level in tiles
const low = (y,size)=>steep(y)?-(size/2+.18)*.3061875/U:0        // how far a piece on a face reaches below its own middle
const SIZE = {4:5, 2:3, 1:2}
const LANES = [
  {name:'Owl Run', at:y=>y<13?1:y<14?2:y<15?3:4, from:2, to:25, mid:y=>2.5+3*bend(y)},
  {name:'Short Cut', at:()=>8, from:2, to:13, mid:()=>9.5},
  {name:'Moonlight', at:y=>y<13?15:y<14?14:y<15?13:12, from:2, to:25, mid:y=>16.5-3*bend(y)}]
// Which pistes are wild tonight, how often snowballs come loose, how many at a time.
const NIGHTS = [{lanes:[0,1],every:13,most:1},{lanes:[0,2],every:10,most:1},{lanes:[0,1,2],every:9,most:2},{lanes:[0,1,2],every:7,most:2},{lanes:[0,1,2],every:5.5,most:3},{lanes:[0,1,2],every:4.5,most:4}]
const TREES = [[6.2,4.6,'a'],[5.8,7.4,'b'],[6.7,9.3,'a'],[5.9,10.9,'c'],[13.4,4.9,'b'],[12.8,7.2,'a'],[13.7,8.9,'c'],[13,10.8,'a'],[1.2,16.6,'a'],[2.2,18.8,'b'],[.6,20.6,'a'],[2.4,22.3,'c'],[1,24.4,'b'],
  [18,17,'b'],[17.4,19.6,'a'],[18.7,21.4,'c'],[17.6,23.6,'a'],[8.7,21,'c'],[10.4,22.4,'b'],[18.9,14.2,'c']]
const LAMPS = [[.45,3.4],[5,6],[.35,9],[5.4,12.6],[3.1,17],[8.2,19.4],[3.2,22],[7.35,3.4],[12,6.2],[7.3,9.4],[12.1,12.4],[14.35,3.4],[19,6.4],[14.3,9.2],[17.6,13.2],[11.35,19.2],[16.2,20.6],[11.3,24.4]]
const MUGS = [[7,11.6],[12.4,2.7],[6.4,2.7],[9.6,24.6],[11.7,14.4]]
const HUT = [3-1.0919/U, 17.16]
const GLOW = ['#ffc04d','#4fe3c4','#ff7d9c','#8fb6ff']
const clamp = (v,a,b)=>Math.max(a,Math.min(b,v)), rnd = (a,b)=>a+Math.random()*(b-a)
function bend(y){ const t=clamp((y-11.5)/4,0,1); return t*t*(3-2*t) }
const lev = y=>y<3.5?6:y<11.5?6-(y-3.5)*.375:y<15.5?3:y<23.5?3-(y-15.5)*.375:0
const steep = y=>(y>3.5&&y<11.5)||(y>15.5&&y<23.5)

/** Puts a model with its middle at x,y. under: how far below its neighbours it is drawn (the same spot on the screen, earlier in line). */
function put(id,what,x,y,z,tiles,under=0,look={}){
  const o=(tiles-1)/2+under
  Loaded.add(id,what,{x:x-o,y:y-o,z:z-under,shadow:false,...look})
}
function slide(id,x,y,z,tiles,under=0,look={},seconds=0,ease='line'){ const o=(tiles-1)/2+under; Loaded.move(id,{x:x-o,y:y-o,z:z-under,...look},seconds,ease) }

// ---------- what the player remembers
const old = Loaded.saved() || {}
const mem = {night:clamp(Math.floor(old.night)||1,1,99), near:clamp(+old.near||2,1,6), stars:old.stars&&typeof old.stars==='object'?old.stars:{}, best:+old.best||0}
const keep = ()=>Loaded.save(mem)
const plan = NIGHTS[Math.min(mem.night,NIGHTS.length)-1]

// ---------- the pistes, tile by tile
const cells = new Map()                                     // "x,y" -> {x,y,lane,done,node}
const nodes = new Map(); let serial = 0
LANES.forEach((l,i)=>{ l.wild=plan.lanes.includes(i); l.all=0; l.left=0; l.lit=false
  for(let y=l.from;y<=l.to;y++) for(let k=0;k<4;k++){ const c={x:l.at(y)+k,y,lane:i,done:!l.wild,node:null}; cells.set(c.x+','+y,c); l.all++; if(l.wild)l.left++ } })
const at = (x,y)=>cells.get(x+','+y)
function lay(x,y,size){
  const name=(steep(y)?'steep':'flat')+size+((x*7+y*13+size)%2?'a':'b'), id='s'+(++serial), n={id,x,y,size}
  const cx=x+(size-1)/2, cy=y+(size-1)/2
  put(id,name,cx,cy,lev(cy)+low(y,size),SIZE[size],12,{rot:steep(y)?4:[0,2,4,6][(x+y*3)%4]})
  nodes.set(id,n); for(let j=0;j<size;j++)for(let i=0;i<size;i++)at(x+i,y+j).node=n
}
function lift(c){                                            // takes one tile of wild snow away; a large piece breaks into smaller ones
  let n=c.node
  while(n){
    Loaded.remove(n.id); nodes.delete(n.id); if(n.size===1)break
    const h=n.size/2, parts=[[n.x,n.y],[n.x+h,n.y],[n.x,n.y+h],[n.x+h,n.y+h]]; n=null
    for(const [x,y] of parts){ if(c.x>=x&&c.x<x+h&&c.y>=y&&c.y<y+h){ n={id:'none',x,y,size:h}; if(h===1)n=null }else lay(x,y,h) }
  }
  c.node=null; c.done=true
}
function layLane(l){
  for(let y=l.from;y<=l.to;){
    const x=l.at(y), same=k=>y+k-1<=l.to&&Array.from({length:k}).every((_,j)=>l.at(y+j)===x&&steep(y+j)===steep(y))
    if(steep(y)&&same(4)){ lay(x,y,4); y+=4 } else if(same(2)){ lay(x,y,2); lay(x+2,y,2); y+=2 } else { for(let k=0;k<4;k++)lay(x+k,y,1); y++ }
  }
}

// ---------- the state of the round
let mode='intro', clock=0, remaining=110
const g={x:9.6,y:26,a:Math.PI,v:0,tilt:0,sound:0,puff:0,bump:0}   // a: 0 looks downhill (+y), a quarter turn looks along +x
let turbo=.5, burning=false, wantTurbo=false, flow=0, flowGap=9, mult=1, shown={}
const held=new Set(); let finger=null
const balls=[]; let nextBall=9, mug=null, nextMug=16, gondola=null, skiers=[], lights=[], seen={}, spray=0, crumbs=false, big=0, step=0, wonAt=0, beat=0
const cam={x:0,y:0,near:1}; let half={}, tuned=false

const total=()=>LANES.reduce((s,l)=>s+l.left,0)
function sign(where,text){ if(shown[where]!==text){ shown[where]=text; Loaded.show(where,text) } }
function shout(text,seconds){ sign('big',text); big=seconds }
function keys(){ const t=turbo>=.99?'TURBO':turbo>=.25?'Turbo '+Math.floor(turbo*4)*25+'%':'· · ·'; if(shown.keys!==t&&!wantTurbo){ shown.keys=t; Loaded.buttons([{id:'turbo',text:t,name:'Turbo',side:'right'}]) } }
function word(x,y,z,text,color){ const id='w'+(++serial%12); Loaded.add(id,'text',{x,y,z,text,color,scale:1.15,life:1}); Loaded.move(id,{z:z+1.6,alpha:0},1,'in') }
function burst(x,y,z,color,n,power=1){ for(let i=0;i<n;i++){ const id='p'+(++serial%46), a=rnd(0,6.28), d=rnd(.5,1.7)*power; Loaded.add(id,'spark',{x,y,z:z+.3,color,scale:rnd(.25,.6)*power,life:.7}); Loaded.move(id,{x:x+Math.cos(a)*d,y:y+Math.sin(a)*d,z:z+rnd(.3,1.6)*power,alpha:0},.7,'out') } }

function lightLane(i,quick){                                 // small coloured lamps run down both sides of a finished piste
  const l=LANES[i]; l.lit=true; let k=0
  for(let y=l.from;y<=l.to;y+=2.4) for(const s of [-1,1]) lights.push({at:clock+(quick?0:k*.05),x:l.mid(y)+s*2.12,y,color:GLOW[(k++)%4],id:'l'+i+'-'+k,quick})
}

Loaded.on('start',()=>{
  Loaded.player({hidden:true}); Loaded.hide('start'); Loaded.control({walk:false,pointer:true})
  LANES.forEach((l,i)=>l.wild?layLane(l):lightLane(i,true))
  TREES.forEach(([x,y,k],i)=>put('t'+i,'fir'+k,x,y,lev(y)-.04,k==='a'?3:2))
  LAMPS.forEach(([x,y],i)=>put('o'+i,'lamppost',x,y,lev(y),1))
  put('hut','hut',9.6,HUT[1],HUT[0],4); LAMPS.forEach(([x,y],i)=>{ Loaded.add('h'+i,'spark',{x,y,z:lev(y)+2.25,color:'#ffb04d',scale:1}) })
  put('gondola','gondola',.35,27.2,2.6,2)
  Loaded.add('host','sola',{x:13.95,y:1.5,z:6,dir:4,pose:'wave',scale:.8,shadow:false}); Loaded.move('host',{pose:'wave'})
  drawGroomer(); aim(10,13.5,3,Math.max(1.02,mem.near*.5),0); keys()
  shout('Night '+mem.night,1.7); Loaded.sound('whoosh',.6,.5)
  Loaded.say(mem.night===1?'Drive over the wild snow and make it smooth before the skiers come.':plan.most>1?'Watch the steep faces: snowballs come loose in twos.':'More snow tonight. Smash the snowballs before they spoil your work.')
})

// ---------- steering: keys go along the pistes, a finger is held where the machine should go
const KEYS={arrowleft:[-1,0],a:[-1,0],arrowright:[1,0],d:[1,0],arrowup:[0,-1],w:[0,-1],arrowdown:[0,1],s:[0,1]}
Loaded.on('keydown',({key})=>{ const k=key.toLowerCase(); if(KEYS[k])held.add(k); if(k===' ')wantTurbo=true })
Loaded.on('keyup',({key})=>{ const k=key.toLowerCase(); held.delete(k); if(k===' '){ wantTurbo=false; keys() } })
Loaded.on('button',({id,down})=>{ if(id==='turbo'){ wantTurbo=down; if(!down)keys() } })
const px=(x,y,z)=>[(x-y)*32,(x+y)*16-z*32]
function touch(t){
  const X=(t.x-t.y)*32, Y=(t.x+t.y)*16
  if(!tuned&&mode==='drive'){                                // the first touches tell how much of the mountain fits on this screen
    if(Math.abs(t.sx)>.12)half.w=(X-cam.x)/t.sx; if(Math.abs(t.sy)>.12)half.h=(Y-cam.y)/t.sy
    if(half.w>0&&half.h>0){ tuned=true; mem.near=clamp(mem.near*(half.w<half.h?half.w/255:half.h/330),1,6); keep() }
  }
  const [gx,gy]=px(g.x,g.y,lev(g.y)); finger=[X-gx,Y-gy]
}
Loaded.on('press',t=>touch(t)); Loaded.on('drag',t=>{ if(finger)touch(t) }); Loaded.on('release',()=>finger=null)
function wish(){
  let x=0,y=0; for(const k of held){ x+=KEYS[k][0]; y+=KEYS[k][1] }
  if(!x&&!y&&finger&&Math.hypot(...finger)>22){ const m=steep(g.y)?12:0, [X,Y]=finger, d=32*(32+m); x=((16+m)*X+32*Y)/d; y=(32*Y-16*X)/d }
  const l=Math.hypot(x,y); return l?[x/l,y/l]:null
}

function aim(x,y,z,near,pace){ if(mode!=='won'){ x=clamp(x,3.2,16); const l=y; y=clamp(y,4,22.6); z+=lev(y)-lev(l) }  // never half a screen of dark
  Loaded.camera({x,y,z,near},pace); const [X,Y]=px(x,y,z); cam.tx=X; cam.ty=Y; cam.pace=pace; if(!pace){ cam.x=X; cam.y=Y } }

function drawGroomer(){
  const i=((Math.round(g.a/(Math.PI/8))%16)+16)%16, bake=i%4, rot=(4-2*(i>>2)+8)%8, q=i*Math.PI/8, m=steep(g.y)?12:0
  const flat=Math.atan2(16*(Math.sin(q)+Math.cos(q)),32*(Math.sin(q)-Math.cos(q))), real=Math.atan2(16*(Math.sin(g.a)+Math.cos(g.a))+m*Math.cos(g.a),32*(Math.sin(g.a)-Math.cos(g.a)))
  let t=(real-flat)*180/Math.PI; t=((t+540)%360)-180; g.tilt+=(clamp(t,-19,19)-g.tilt)*.22
  const z=(lev(g.y-.7)+lev(g.y)+lev(g.y+.7))/3+(g.v>.5?Math.sin(clock*31)*.008:0)
  const sn=Math.sin(g.a), cs=Math.cos(g.a)   // no light in the empty air beside the mountain
  put('beam','beam'+bake,g.x,g.y,z,8,5,{rot,tilt:g.tilt,alpha:(.95+Math.sin(clock*9)*.05)*clamp(1.6*Math.min(g.x+sn*2.6+.6,20.4-g.x-sn*2.6,27.9-g.y-cs*2.6,g.y+cs*2.6+.3),0,1)}); put('g','groomer'+bake,g.x,g.y,z,4,0,{rot,tilt:g.tilt}); g.z=z
  Loaded.add('flash','spark',{x:g.x,y:g.y,z:z+1.75,color:'#ff8a1c',scale:.5+.5*Math.max(0,Math.sin(clock*7)),shadow:false})
}

function drive(dt){
  const w=wish(); let top=0
  if(w){
    let d=Math.atan2(w[0],w[1])-g.a; d=((d+Math.PI*3)%(Math.PI*2)+Math.PI*2)%(Math.PI*2)-Math.PI
    g.a+=clamp(d,-3.7*dt,3.7*dt); const on=at(Math.round(g.x),Math.round(g.y)), climb=steep(g.y)?Math.cos(g.a):0
    top=3.7*(Math.abs(d)>1.5?.3:Math.abs(d)>.7?.65:1)*(1+climb*.16)*(on?1:.85)
  }
  burning=wantTurbo&&turbo>0&&!!w&&mode==='drive'
  if(burning){ top*=1.6; turbo=Math.max(0,turbo-dt/3.6); if(Math.random()<dt*26)burst(g.x-Math.sin(g.a)*1.1,g.y-Math.cos(g.a)*1.1,lev(g.y),'#ff9b3d',1,.8) }
  g.v+=(top-g.v)*(1-Math.exp(-dt*(top>g.v?4.5:6))); g.x+=Math.sin(g.a)*g.v*dt; g.y+=Math.cos(g.a)*g.v*dt
  let hit=0; const push=(x,y,r)=>{ const dx=g.x-x,dy=g.y-y,l=Math.hypot(dx,dy)||.01; if(l<r){ g.x=x+dx/l*r; g.y=y+dy/l*r; hit=Math.max(hit,-(Math.sin(g.a)*dx+Math.cos(g.a)*dy)/l) } }
  for(const [x,y] of TREES)push(x,y,1.02); for(const [x,y] of LAMPS)push(x,y,.86)
  const hx=clamp(g.x,8,11.2), hy=clamp(g.y,15.9,18.2); push(hx,hy,.85)
  g.x=clamp(g.x,1.15,18.35); g.y=clamp(g.y,1.75,26.4)
  if(hit>.6&&g.v>1.6&&clock-g.bump>.7){ g.bump=clock; g.v*=.25; Loaded.sound('hit',.6,.5); burst(g.x+Math.sin(g.a),g.y+Math.cos(g.a),lev(g.y)+.6,'#cfe0ff',6) }
  if(g.v>.4&&clock-g.sound>.42){ g.sound=clock; Loaded.sound('roll',burning?.62:.42+g.v*.03,.13) }
}

function groom(dt){
  flowGap+=dt; let n=0
  if(g.v>.5){ const s=Math.sin(g.a), c=Math.cos(g.a), bx=g.x-s*.95, by=g.y-c*.95, X=Math.round(bx), Y=Math.round(by)
    for(let y=Y-2;y<=Y+2;y++)for(let x=X-2;x<=X+2;x++){ const q=at(x,y); if(!q||q.done)continue
      const dx=x-bx, dy=y-by; const along=dx*s+dy*c; if(along>-.5&&along<1.25&&Math.abs(dx*c-dy*s)<1.1){ lift(q); n++; const l=LANES[q.lane]; l.left--; if(!l.left)laneDone(q.lane) } }
    if(n){ flow+=n; flowGap=0; turbo=Math.min(1,turbo+n/110); const m=Math.min(5,1+Math.floor(flow/18)); if(m>mult)Loaded.sound('coin',.8+m*.12,.35); mult=m; Loaded.addScore(5*n*mult); Loaded.sound('tick',.5+Math.min(1.1,flow*.007),.22)
      for(let i=0;i<2;i++){ const id='f'+(++spray%16), o=rnd(-1,1); Loaded.add(id,'spark',{x:bx+c*o,y:by-s*o,z:lev(by)+.15,color:'#a9c8ff',scale:rnd(.2,.42),life:.55}); Loaded.move(id,{x:bx+c*o*1.2-s*.7,y:by-s*o*1.2-c*.7,z:lev(by)+rnd(.4,.9),alpha:0},.55,'out') } } }
  if(flowGap>1.5&&flow){ flow=0; mult=1 }
}
function laneDone(i){
  lightLane(i); Loaded.addScore(200); Loaded.sound('win',1,.7); if(total())shout(LANES[i].name+' done!',1.6)
  for(const b of balls)if(b.lane===i)pop(b,false)
}

// ---------- snowballs: they come loose at the top of a face and spoil a line of finished piste, unless the blade gets them
function loose(){
  const faces=[]; LANES.forEach((l,i)=>{ if(!l.wild||l.lit)return; for(const y0 of [4,16]){ if(y0+7>l.to)continue; let n=0; for(let y=y0;y<y0+8;y++)for(let k=0;k<4;k++)n+=at(l.at(y)+k,y).done?1:0; if(n>5)faces.push([i,y0]) } })
  if(!faces.length)return false; const [lane,y0]=faces[Math.floor(Math.random()*faces.length)], l=LANES[lane], id='b'+(++serial)
  const x=l.at(y0)+rnd(.2,2.8); if(Math.hypot(x-g.x,y0-g.y)<3)return false
  balls.push({id,lane,x,y:y0-.4,end:y0+8.6,v:0,wait:1.3,roll:0,size:.8,face:-1}); Loaded.sound('slide',.6,.6); Loaded.add(id+'!','text',{x:x+9,y:y0+8.6,z:lev(y0)+10.7,text:'!',color:'#ff5a3c',scale:2}); return true
}
function pop(b,score){
  b.gone=true; Loaded.remove(b.id); Loaded.remove(b.id+'!'); burst(b.x,b.y,lev(b.y)+.3,'#dbe8ff',12,1.2)
  if(score){ Loaded.addScore(50); Loaded.sound('pins',.8,.7); word(b.x,b.y,lev(b.y)+1.4,'+50','#ffe08a'); turbo=Math.min(1,turbo+.15) }else Loaded.sound('land',.8,.4)
}
function rollBalls(dt){
  nextBall-=dt; if(nextBall<=0){ nextBall=balls.length<plan.most&&loose()?plan.every*rnd(.75,1.25):1.2 }
  for(const b of balls){ if(b.gone)continue
    if(b.wait>0){ b.wait-=dt; if(b.wait<=0){ Loaded.remove(b.id+'!'); Loaded.sound('roll',.8,.5) } }
    else { b.v=Math.min(4.1,b.v+dt*2.2); b.y+=b.v*dt; b.roll+=b.v*dt/(.46*b.size); b.size=Math.min(1.35,b.size+dt*.16); const c=at(Math.round(b.x),Math.round(b.y))
      if(c&&c.done&&!LANES[c.lane].lit&&nodes.size<150){ c.done=false; LANES[c.lane].left++; lay(c.x,c.y,1); if(!b.told){ b.told=true; if(!seen.ball){ seen.ball=true; Loaded.say('A snowball spoils the piste. Ram it with the blade!') } } } }
    const f=Math.floor(b.roll/(Math.PI/8))%4, z=lev(b.y)+(b.wait>0?0:Math.abs(Math.sin(b.roll))*.06), look={scale:b.size,tilt:b.wait>0?Math.sin(clock*30)*4:0}
    if(f!==b.face){ b.face=f; put(b.id,'ball'+f,b.x,b.y,z,2,0,look) }else slide(b.id,b.x,b.y,z,2,0,look)
    if(Math.hypot(b.x-g.x-Math.sin(g.a)*.5,b.y-g.y-Math.cos(g.a)*.5)<.95+b.size*.4)pop(b,true); else if(b.y>b.end)pop(b,false) }
  for(let i=balls.length;i--;)if(balls[i].gone)balls.splice(i,1)
}

// ---------- a mug of cocoa now and then: a full turbo
function mugs(dt){
  if(!mug){ nextMug-=dt; if(nextMug<=0){ const s=MUGS.filter(([x,y])=>Math.hypot(x-g.x,y-g.y)>5), [x,y]=s[Math.floor(Math.random()*s.length)]; mug={x,y,t:0}; put('mug','cocoa',x,y,lev(y),2); Loaded.add('mugglow','spark',{x,y,z:lev(y)+1.25,color:'#ffcf5a',scale:1}); Loaded.sound('pop',.7,.5); if(!seen.mug){ seen.mug=true; Loaded.say('Hot cocoa! It fills your turbo.') } } return }
  mug.t+=dt; slide('mug',mug.x,mug.y,lev(mug.y)+.12+Math.sin(mug.t*3)*.1,2)
  if(Math.hypot(mug.x-g.x,mug.y-g.y)<1.45){ Loaded.remove('mug'); Loaded.remove('mugglow'); burst(mug.x,mug.y,lev(mug.y)+.5,'#ffcf5a',14); Loaded.sound('coin',1,.8); word(mug.x,mug.y,lev(mug.y)+1.3,'Full turbo','#ffd66b'); turbo=1; keys(); mug=null; nextMug=24 }
}

// ---------- the first gondola: the clock everybody can see
function ride(){
  if(remaining<38&&!gondola){ gondola=1; Loaded.say('The first gondola is on its way up!'); Loaded.sound('go',.7,.7); slide('gondola',.35,3.2,8.7,2,0,{},31) }
  if(remaining<6.5&&gondola===1){ gondola=2; if(total()){ Loaded.say('They are here!'); Loaded.sound('zap',.7,.5); skiers=LANES.map((l,i)=>i).filter(i=>LANES[i].wild).map((lane,k)=>({id:'k'+k,who:['cub','lioness','rook'][k],lane,y:2.4-k*1.1,v:3.2,s:k})); aim(g.x,g.y,g.z,mem.near,.5) } }
}
function ski(dt){
  for(const k of skiers){ if(k.down)continue
    k.y+=k.v*dt; k.v=Math.min(5.4,k.v+dt*1.2); const l=LANES[k.lane], end=l.to+(k.lane===1?-.6:.8), w=Math.sin(k.y*.9+k.s*2), x=l.mid(k.y)+w*1.15, z=lev(k.y); if(k.y<.6)continue
    const dir=Math.cos(k.y*.9+k.s*2)>.45?3:Math.cos(k.y*.9+k.s*2)<-.45?5:4, tilt=-w*7
    if(k.y>end){ if(!k.home){ k.home=true; k.down=true; Loaded.move(k.id,{pose:'wave',dir:4}) } continue }
    if(!k.on){ k.on=true; Loaded.add(k.id,k.who,{x,y:k.y,z:z+.06,dir,pose:'stand',shadow:false,scale:.8}); put(k.id+'s','skis',x,k.y,z,2,.3) }
    Loaded.move(k.id,{x,y:k.y,z:z+.06,dir,tilt}); slide(k.id+'s',x,k.y,z,2,.3)
    if(Math.random()<dt*14)burst(x,k.y-.4,z,'#cfe2ff',1,.6)
    const c=at(Math.round(x),Math.round(k.y)); if(c&&!c.done){ k.down=true; Loaded.move(k.id,{tilt:96,z:z+.1},.25,'in'); Loaded.sound('hit',1.2,.7); burst(x,k.y,z+.3,'#dbe8ff',14,1.1); word(x,k.y,z+1.6,'Oof!','#ffffff') } }
}

function hints(){
  const n=total(); let best=null,b2=1e9; const few=n<=10
  for(const c of cells.values()){ if(c.done)continue; const d=(c.x-g.x)**2+(c.y-g.y)**2; if(d<b2){ b2=d; best=c } }
  if(few||crumbs){ let i=0; for(const c of cells.values())if(!c.done&&i<10&&few){ Loaded.add('c'+i,'spark',{x:c.x,y:c.y,z:lev(c.y)+.35,color:'#59ffd6',scale:.7+.3*Math.sin(clock*8+i)}); i++ } for(;i<10;i++)Loaded.remove('c'+i); crumbs=few }
  if(best&&b2>10&&flowGap>.9){ const [ax,ay]=px(best.x,best.y,lev(best.y)), [bx,by]=px(g.x,g.y,g.z), a=Math.atan2(ay-by,ax-bx), r=86+Math.sin(clock*8)*5, X=bx+Math.cos(a)*r, Y=by+Math.sin(a)*r-14; const z=g.z+4, s=(Y+z*32)/16, d=X/32
    Loaded.add('hint','text',{x:(s+d)/2,y:(s-d)/2,z,text:'▲',color:'#59ffd6',scale:1.7,tilt:a*180/Math.PI+90}) }else Loaded.remove('hint')
}

function win(){
  mode='won'; wonAt=clock; Loaded.move('host',{pose:'dance'}); for(const b of balls)pop(b,false); Loaded.remove('hint'); for(let i=0;i<10;i++)Loaded.remove('c'+i); if(mug){ Loaded.remove('mug'); Loaded.remove('mugglow') }
  const left=Math.floor(remaining), tiles=LANES.reduce((s,l)=>s+(l.wild?l.all:0),0), used=110-left, stars=used<=4+tiles*.33?3:used<=4+tiles*.42?2:1; Loaded.addScore(left*10+stars*100); win.stars=stars; win.left=left
  win.night=mem.night; mem.stars[mem.night]=Math.max(stars,mem.stars[mem.night]||0); mem.night=Math.min(99,mem.night+1); keep()
  win.long=Math.min(6.2,remaining-.5); shout('★'.repeat(stars)+'☆'.repeat(3-stars),2.6); sign('left',''); sign('right',''); Loaded.sound('win',1.1,1)
  skiers=[0,2,1,0,2].map((lane,k)=>({id:'k'+k,who:['cub','lioness','rook','lion','dark-lion'][k],lane,y:2-k*2.2,v:5,s:k*1.7})); aim(10,12.9,3.4,Math.max(1.06,mem.near*.52),1.1); if(!gondola)slide('gondola',.35,3.2,8.7,2,0,{},5)
}

Loaded.on('tick',({dt})=>{
  clock+=dt; const s=Loaded.state(); remaining=s.seconds
  if(cam.pace){ const i=1-Math.exp(-dt*4/cam.pace); cam.x+=(cam.tx-cam.x)*i; cam.y+=(cam.ty-cam.y)*i }
  if(big>0&&(big-=dt)<=0)sign('big','')
  for(let i=lights.length;i--;){ const l=lights[i]; if(l.at<=clock){ Loaded.add(l.id,'spark',{x:l.x,y:l.y,z:lev(l.y)+.42,color:l.color,scale:l.quick?.5:1.3}); if(!l.quick){ Loaded.move(l.id,{scale:.5},.4,'out'); if(i%4===0)Loaded.sound('pop',1+Math.random()*.6,.25) } lights.splice(i,1) } }
  if(mode==='intro'){
    if(clock>1.7&&step<1){ step=1; aim(g.x,g.y-1.2,0,mem.near,.7); sign('low','Arrow keys, or hold a finger where you want to go') }
    if(clock>1.9&&step<2){ step=2; shout('3',.6); Loaded.sound('tick',.7) } if(clock>2.6&&step<3){ step=3; shout('2',.6); Loaded.sound('tick',.7) } if(clock>3.3&&step<4){ step=4; shout('1',.6); Loaded.sound('tick',.7) }
    if(clock>4){ mode='drive'; shout('Go!',.7); Loaded.sound('go',1,.8) }
    drawGroomer(); return
  }
  drive(dt); drawGroomer(); ski(dt)
  if(mode==='won'){ if(Math.random()<dt*5){ const x=rnd(2,18), y=rnd(2,24); burst(x,y,lev(y)+rnd(3,4.5),GLOW[Math.floor(rnd(0,4))],9,2); Loaded.sound('pop',rnd(.5,1),.4) }
    if(clock-wonAt>win.long){ mode='end'; Loaded.show('big',''); Loaded.finish('Night '+win.night+' done with '+win.left+' s to spare · '+win.stars+' of 3 stars') } return }
  if(mode!=='drive')return
  groom(dt); rollBalls(dt); mugs(dt); beat=(beat+1)%6; if(beat===0)hints(); if(beat===3){ ride(); keys() }   // what need not be new in every picture takes turns: a turn has only ten milliseconds
  if(clock>11&&shown.low)sign('low','')
  const oof=remaining<=2&&total()>8&&skiers.find(k=>k.down&&!k.home)       // too late: show who lies in the wild snow
  if(oof)aim(LANES[oof.lane].mid(oof.y),oof.y+1.5,lev(oof.y),mem.near,.35); else aim(g.x+Math.sin(g.a)*g.v*.35,g.y+Math.cos(g.a)*g.v*.35,g.z+.4,mem.near,.45)
  if(beat===2)sign('left',LANES.filter(l=>l.wild).map(l=>l.name.replace(' ','\u00a0')+'\u00a0'+(l.left?Math.floor(100-100*l.left/l.all)+'%':'✓')).join('\u00a0\u00a0 ')); sign('right',mult>1?'Flow ×'+mult:'')
  if(remaining<=10&&total()&&shown.count!==remaining){ shown.count=remaining; Loaded.sound('tick',1.3,.6) }
  if(!total())win(); else if(remaining<=1&&!shown.lost){ shown.lost=true; Loaded.sound('lose',1,.8) }
})
