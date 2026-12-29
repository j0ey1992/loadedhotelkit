
// ================= Your game. This small one works, so you can see how the parts fit together. Replace all of it.
// Catch the falling parcels before they break. Each level drops them faster; three broken ones and it is over.
const me={x:5,y:5,vx:0,vy:0}, LEVEL=mem.level, NEED=8+LEVEL*2, pause=Math.max(.55,1.7-LEVEL*.13)
const parcels=[]; let caught=0, broken=0, next=0, dash=0, streak=0
// To test: auto=me=>{ const p=[...parcels].sort((a,b)=>a.z/a.v-b.z/b.v)[0]; return p&&!near(p,me,.3)?{x:(p.x-me.x)/Math.hypot(p.x-me.x,p.y-me.y),y:(p.y-me.y)/Math.hypot(p.x-me.x,p.y-me.y)}:null }
function act(){ if(phase!=='play'||dash>-.7)return; dash=.22; Loaded.sound('whoosh',1.2,.5); burst(me.x,me.y,0,'#8fd0ff',5,.7) }
Loaded.on('start',()=>{ Loaded.hide('start'); Loaded.control({walk:false,pointer:true}); Loaded.buttons([{id:'act',text:'Dash',side:'right'}])
  opening('Level '+LEVEL,'Catch the parcels before they hit the floor.',()=>next=0) })
Loaded.on('tick',({dt})=>{ turn(dt); dash-=dt
  const size=Loaded.state().screen; const tall=size.width<size.height; cam.across=tall?8:16; cam.box=tall?[2.5,2.5,7.5,7.5]:[4,4,6,6]
  if(phase==='play'){
    glide(me,wish(me),dash>0?11:4.6,dash>0?30:9,dt); me.x=clamp(me.x,.6,9.4); me.y=clamp(me.y,.6,9.4)
    if((next-=dt)<=0){ next=pause*rnd(.8,1.2); const id='b'+(++serial), fall=Math.max(1.5,2.6-LEVEL*.1), a=rnd(0,6.28), r=rnd(1,4), p={id,x:clamp(me.x+Math.cos(a)*r,1,9),y:clamp(me.y+Math.sin(a)*r,1,9),z:9,v:9/fall}
      parcels.push(p); warn(id+'s',p.x,p.y,0,fall); Loaded.add(id,'ball',{x:p.x,y:p.y,z:9,color:pick(['#e0b34a','#d2574a','#4a8fd2'])}) }
    for(const p of parcels){ p.z-=p.v*dt; Loaded.move(p.id,{z:Math.max(0,p.z),tilt:p.z*40})
      if(p.z<1.5&&near(p,me,.95)){ p.gone=true; caught++; streak++; const n=10*Math.min(5,1+Math.floor(streak/3)); Loaded.addScore(n); Loaded.sound('coin',.8+Math.min(1,streak*.06)); burst(p.x,p.y,1,'#ffd66b'); word(p.x,p.y,1.6,'+'+n); ring(p.x,p.y,0,'#ffd66b') }
      else if(p.z<=0){ p.gone=true; broken++; streak=0; Loaded.sound('hit',.8); cam.hit(1); burst(p.x,p.y,0,'#ff6a5a',12); word(p.x,p.y,1,'Broken!','#ff8a7a') }
      if(p.gone){ Loaded.remove(p.id); Loaded.remove(p.id+'s') } }
    for(let i=parcels.length;i--;)if(parcels[i].gone)parcels.splice(i,1)
    sign('left',caught+' of '+NEED); sign('right','●'.repeat(3-broken)+'○'.repeat(broken))
    if(broken>=3)lost('Three parcels broke'); else if(caught>=NEED)won(3-broken,'Every parcel is safe')
  }
  const l=Math.hypot(me.vx,me.vy); Loaded.player({x:me.x,y:me.y,z:0,...(l>.4?{dir:(Math.round(Math.atan2(me.vy,me.vx)/(Math.PI/4))+10)%8}:{})})
  cam.go(dt,me,{x:me.vx*.12,y:me.vy*.12})
})
