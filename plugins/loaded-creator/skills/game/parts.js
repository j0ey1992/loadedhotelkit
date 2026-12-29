// Ready-made parts for a game that feels good. Copy the whole file to the top of game.js, then write your own rules under it.
// Everything here is plain: read it, change it, throw away what you do not use. Your handlers together have about ten milliseconds.
const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)), rnd=(a,b)=>a+Math.random()*(b-a), pick=l=>l[Math.floor(Math.random()*l.length)]
const near=(a,b,r)=>Math.hypot(a.x-b.x,a.y-b.y)<r
let clock=0, serial=0

// ---- Words. sign() only sends what is new, so you may call it every turn. shout() goes away by itself.
const shown={}; let quiet=0
function sign(where,text){ if(shown[where]!==text){ shown[where]=text; Loaded.show(where,text) } }
function shout(text,seconds=1){ sign('big',text); quiet=clock+seconds }

// ---- What you see when something happens. Every hit, catch and mistake gets one of these and a sound.
function burst(x,y,z,color,n=8,power=1){ for(let i=0;i<n;i++){ const id='p'+(++serial%60), a=rnd(0,6.28), d=rnd(.4,1.5)*power
  Loaded.add(id,'spark',{x,y,z:z+.3,color,scale:rnd(.25,.6)*power,life:.7}); Loaded.move(id,{x:x+Math.cos(a)*d,y:y+Math.sin(a)*d,z:z+rnd(.3,1.5)*power,alpha:0},.7,'out') } }
function word(x,y,z,text,color='#ffe08a'){ const id='w'+(++serial%12); Loaded.add(id,'text',{x,y,z,text,color,scale:1.2,life:1}); Loaded.move(id,{z:z+1.6,alpha:0},1,'in') }
function ring(x,y,z,color){ const id='r'+(++serial%8); Loaded.add(id,'ring',{x,y,z:z+.03,color,scale:.3,life:.5}); Loaded.move(id,{scale:2.4,alpha:0},.5,'out') }
/** A shadow on the floor before something lands there: a warning you can read at a glance. */
function warn(id,x,y,z,seconds){ Loaded.add(id,'disc',{x,y,z:z+.02,color:'#1a0f14',alpha:.2,scale:.3,life:seconds}); Loaded.move(id,{alpha:.75,scale:1.1},seconds,'in') }

// ---- The camera: rides along a little ahead, and shakes when it hurts. Call cam.go() once a turn, last.
// box: the camera stays between these tiles [x from, y from, x to, y to], so that no screen is half dark. Try it in every corner.
const cam={shake:0,across:12,box:[-99,-99,99,99],hit(power=1){cam.shake=Math.max(cam.shake,power)},
  go(dt,at,ahead={x:0,y:0}){ cam.shake=Math.max(0,cam.shake-dt*3); const s=cam.shake*cam.shake*.22
    Loaded.camera({x:clamp(at.x+ahead.x,cam.box[0],cam.box[2])+rnd(-s,s),y:clamp(at.y+ahead.y,cam.box[1],cam.box[3])+rnd(-s,s),z:(at.z||0)+.4,across:cam.across},.25) }}

// ---- Steering that is the same with keys, with a finger and with thumbs. wish(me) is where the player wants to go: a direction, or null.
const KEYS={arrowleft:[-1,1],a:[-1,1],arrowright:[1,-1],d:[1,-1],arrowup:[-1,-1],w:[-1,-1],arrowdown:[1,1],s:[1,1]}   // left on the keys is left on the screen
const held=new Set(), down=new Set(); let finger=null
/** While you test: a function that gives the direction a decent player would take. The game then plays itself, and shows whether it can be won. null in the game you send. */
let auto=null
Loaded.on('keydown',({key})=>{ const k=key.toLowerCase(); if(KEYS[k])held.add(k); else if(!down.has(k)){ down.add(k); if(k===' '||k==='enter')act() } })
Loaded.on('keyup',({key})=>{ const k=key.toLowerCase(); held.delete(k); down.delete(k) })
Loaded.on('press',t=>finger=t); Loaded.on('drag',t=>{ if(finger)finger=t }); Loaded.on('release',()=>finger=null)
Loaded.on('button',e=>{ if(e.id==='act'){ if(e.down){ down.add(' '); act() }else down.delete(' ') } })
function wish(me){ if(auto)return auto(me); let x=0,y=0; for(const k of held){ x+=KEYS[k][0]; y+=KEYS[k][1] }
  if(!x&&!y&&finger&&!near(finger,me,.35)){ x=finger.x-me.x; y=finger.y-me.y }
  const l=Math.hypot(x,y); return l?{x:x/l,y:y/l}:null }
/** Speeds up and slows down with weight. me needs x, y, vx, vy. grip: 9 on carpet, 1.5 on ice. */
function glide(me,want,top,grip,dt){ const k=1-Math.exp(-grip*dt); me.vx+=((want?want.x*top:0)-me.vx)*k; me.vy+=((want?want.y*top:0)-me.vy)*k; me.x+=me.vx*dt; me.y+=me.vy*dt }
/** Keeps two round things apart and tells how hard they met (0: they do not touch). */
function bump(me,x,y,r){ const dx=me.x-x,dy=me.y-y,l=Math.hypot(dx,dy)||.01; if(l>=r)return 0
  me.x=x+dx/l*r; me.y=y+dy/l*r; const into=-(me.vx*dx+me.vy*dy)/l; if(into>0){ me.vx+=dx/l*into*1.4; me.vy+=dy/l*into*1.4 } return Math.max(.01,into) }

// ---- What the player keeps from one visit to the next: the level they are on, their stars.
const old=Loaded.saved()||{}, mem={level:clamp(Math.floor(old.level)||1,1,99),stars:old.stars&&typeof old.stars==='object'?old.stars:{}}
/** Ends a won round: 1 to 3 stars, the next level is open. */
function won(stars,words){ if(phase==='over')return; phase='over'; const was=mem.level; mem.stars[was]=Math.max(stars,mem.stars[was]||0); mem.level=Math.min(99,was+1); Loaded.save(mem)
  shout('★'.repeat(stars)+'☆'.repeat(3-stars),9); Loaded.sound('win'); later(2.4,()=>Loaded.finish(words+' · '+stars+' of 3 stars')) }
function lost(words){ if(phase==='over')return; phase='over'; cam.hit(1.4); Loaded.sound('lose'); later(1.3,()=>Loaded.lose(words)) }

// ---- The order of a round: a look at the whole place, three, two, one, play. later() does something after a while.
let phase='look'; const plan=[]
function later(seconds,run){ plan.push({at:clock+seconds,run}) }
/** Call this in "start". title: "Night 3". how: one sentence. begin: what happens at Go. */
function opening(title,how,begin){ shout(title,1.6); Loaded.say(how); Loaded.sound('whoosh',.7,.5)
  for(const [n,t] of [['3',1.7],['2',2.4],['1',3.1]])later(t,()=>{ shout(n,.6); Loaded.sound('tick',.7) })
  later(3.8,()=>{ phase='play'; shout('Go!',.7); Loaded.sound('go'); begin() }) }
/** Call this first in "tick". */
function turn(dt){ clock+=dt; if(shown.big&&clock>quiet)sign('big',''); for(let i=plan.length;i--;)if(plan[i].at<=clock)plan.splice(i,1)[0].run() }
