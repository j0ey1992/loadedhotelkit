// The live window: shows what is being made and refreshes by itself. It listens on this computer only.
//   node start/live.mjs                 the window alone
//   node start/live.mjs --run claude    the window, and Claude Code (or codex, or grok) in this terminal
import http from 'node:http';import fs from 'node:fs';import path from 'node:path';import {spawn} from 'node:child_process';import {fileURLToPath} from 'node:url';import {randomBytes} from 'node:crypto';
const HERE=path.dirname(fileURLToPath(import.meta.url)),ROOT=path.resolve(HERE,'..'),at=(...p)=>path.join(ROOT,...p),args=process.argv.slice(2),who=args[args.indexOf('--run')+1],run=args.includes('--run'),quiet=args.includes('--no-open'),HOTEL=process.env.LOADED_HOTEL||'https://loadedhotel.com';
const key=randomBytes(16).toString('hex'),made=[];let port=+process.env.PORT||4860,shown={kind:'none',v:0},last='',busy=false;
const time=f=>{try{const s=fs.statSync(f);return s.mtimeMs+':'+s.size}catch{return''}},list=d=>{try{return fs.readdirSync(d)}catch{return[]}};
const kit=(...a)=>new Promise(done=>{const p=spawn(process.execPath,[at('sdk/loaded.mjs'),...a],{cwd:ROOT,windowsHide:true});let o='',e='';p.stdout.on('data',b=>o+=b);p.stderr.on('data',b=>e+=b);p.on('close',c=>{let v=null;try{v=JSON.parse(o)}catch{}done({ok:c===0,v,text:(e||o).trim().split('\n').pop()?.slice(0,300)||''})})});
/** The newest thing somebody worked on: the room or game, or one piece of furniture for the shop. */
function newest(){
 const world=['world.json','game.js',...list(at('assets')).map(f=>'assets/'+f)].map(f=>[f,time(at(f))]).filter(x=>x[1]),wt=Math.max(0,...world.map(x=>+x[1].split(':')[0]));let piece=null,pt=0;
 for(const n of list(at('furniture')))for(const f of['beside.png','draft.png']){const t=+time(at('furniture',n,'out',f)).split(':')[0]||0;if(t>pt){pt=t;piece=[n,f]}}
 return pt>wt&&piece?{kind:'piece',name:piece[0],file:piece[1],sign:'p'+piece+pt}:world.length?{kind:'world',sign:'w'+world.join()}:{kind:'none',sign:''}}
async function look(){
 if(busy)return;let n=newest();if(n.kind==='world'&&title(at('world.json'))==='Harbour workshop')n={kind:'none',sign:'n'};if(n.sign===last)return;busy=true;
 try{
  await new Promise(r=>setTimeout(r,400));if(n.kind!=='none'&&newest().sign!==n.sign)return; // still being written
  if(n.kind==='piece')shown={kind:'piece',v:shown.v+1,title:title(at('furniture',n.name,'piece.json'))||n.name,name:n.name,file:n.file,ready:fs.existsSync(at('send',n.name+'.zip'))};
  else if(n.kind==='world'){const r=await kit('preview');if(r.ok&&r.v?.path){const dir=path.dirname(r.v.path);made.push(dir);while(made.length>3)fs.rmSync(made.shift(),{recursive:true,force:true});shown={kind:'world',v:shown.v+1,title:title(at('world.json')),dir,ready:true}}else shown={...shown,v:shown.v+1,ready:false,note:'Halfway through a change. It comes back by itself.'}}
  last=n.sign;
 }catch{}finally{busy=false}}
const title=f=>{try{return String(JSON.parse(fs.readFileSync(f,'utf8')).title||'').slice(0,64)}catch{return''}};
const TYPES={'.html':'text/html; charset=utf-8','.js':'text/javascript','.css':'text/css','.json':'application/json','.png':'image/png','.webp':'image/webp','.svg':'image/svg+xml','.woff2':'font/woff2','.wasm':'application/wasm'};
const send=(r,s,b,t='application/json',h={})=>{r.writeHead(s,{'Content-Type':t,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff',...h});r.end(b)};
const server=http.createServer(async(q,r)=>{
 const host=q.headers.host||'';if(host!=='localhost:'+port&&host!=='127.0.0.1:'+port)return send(r,403,'{}');const u=new URL(q.url,'http://localhost');
 if(u.pathname==='/')return send(r,200,fs.readFileSync(path.join(HERE,'page.html'),'utf8').replaceAll('{{key}}',key).replaceAll('{{hotel}}',HOTEL),TYPES['.html']);
 if(u.pathname==='/state')return send(r,200,JSON.stringify({kind:shown.kind,v:shown.v,title:shown.title,note:shown.note||'',ready:!!shown.ready,name:shown.name}));
 if(u.pathname==='/packet'&&shown.dir){const t=fs.readFileSync(path.join(shown.dir,'scene.js'),'utf8');const[scene,code]=t.split(';\nwindow.LOADED_SCENE.code=');const p=JSON.parse(scene.slice(scene.indexOf('{')).replace(/;\s*$/,''));p.code=JSON.parse((code||'""').replace(/;\s*$/,''));return send(r,200,JSON.stringify(p))}
 if(u.pathname==='/piece.png'&&shown.kind==='piece')return send(r,200,fs.readFileSync(at('furniture',shown.name,'out',shown.file)),'image/png');
 if(u.pathname.startsWith('/play/')&&shown.dir){const f=path.resolve(shown.dir,decodeURIComponent(u.pathname.slice(6))||'index.html');if(!f.startsWith(shown.dir+path.sep)||!fs.existsSync(f)||fs.statSync(f).isDirectory())return send(r,404,'');return send(r,200,fs.readFileSync(f),TYPES[path.extname(f)]||'application/octet-stream')}
 if(u.pathname==='/pack'&&q.method==='POST'){ // only this page knows the key
  if(q.headers['x-key']!==key)return send(r,403,'{}');
  if(shown.kind==='piece'){const f=at('send',shown.name+'.zip');return fs.existsSync(f)?send(r,200,fs.readFileSync(f),'application/zip',{'X-Name':shown.name+'.zip'}):send(r,409,JSON.stringify({error:'Say to your helper: pack it. Then press again.'}))}
  const p=await kit('package');if(!p.ok||!p.v?.path)return send(r,409,JSON.stringify({error:'Not ready to send yet. Say to your helper: get it ready to send.',why:p.text}));
  return send(r,200,fs.readFileSync(p.v.path),'application/octet-stream',{'X-Name':path.basename(p.v.path)})}
 send(r,404,'')});
const open=u=>{const[c,...a]=process.platform==='win32'?['rundll32.exe','url.dll,FileProtocolHandler',u]:[process.platform==='darwin'?'open':'xdg-open',u];spawn(c,a,{stdio:'ignore',detached:true}).on('error',()=>{}).unref()};
await new Promise((yes,no)=>{let tries=0;server.on('error',e=>{if(e.code==='EADDRINUSE'&&tries++<20){port++;server.listen(port,'127.0.0.1')}else no(e)});server.on('listening',yes);server.listen(port,'127.0.0.1')});
setInterval(look,800).unref?.();if(!run)setInterval(()=>{},1e9);look();const url='http://localhost:'+port+'/';console.log('  Your live window: '+url+'\n');if(!quiet)open(url);
if(run){
 const hello='Read AGENTS.md. Then greet me in one short friendly line and ask me what I want to make: a game, a room, a character or furniture. I have never written code.';
 const win=process.platform==='win32',set={cwd:ROOT,stdio:'inherit'},p=win?spawn(who+' "'+hello+'"',{...set,shell:true}):spawn(who,[hello],set);process.on('SIGINT',()=>{});
 p.on('error',()=>{console.error('  '+who+' did not start. Close this window and start again.');process.exit(1)});p.on('close',c=>process.exit(c||0));
}
process.on('exit',()=>{for(const d of made)try{fs.rmSync(d,{recursive:true,force:true})}catch{}});
