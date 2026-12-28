// Gives this kit its own Python, once, in the person's own folder. The drawing tools need it.
import fs from 'node:fs';import path from 'node:path';import {spawnSync} from 'node:child_process';import {createHash} from 'node:crypto';
const own=process.argv[2],win=process.platform==='win32',py=path.join(own,'py',win?'Scripts/python.exe':'bin/python');
const works=()=>fs.existsSync(py)&&spawnSync(py,['--version'],{windowsHide:true}).status===0;
if(!works()){
 const cpu=process.arch==='arm64'?'aarch64':'x86_64',name='uv-'+cpu+'-'+(win?'pc-windows-msvc.zip':process.platform==='darwin'?'apple-darwin.tar.gz':'unknown-linux-'+(process.report?.getReport?.().header.glibcVersionRuntime?'gnu':'musl')+'.tar.gz');
 const from='https://github.com/astral-sh/uv/releases/latest/download/'+name,get=async u=>{const r=await fetch(u);if(!r.ok)throw Error(u+' '+r.status);return Buffer.from(await r.arrayBuffer())};
 const [data,sum]=await Promise.all([get(from),get(from+'.sha256')]);if(createHash('sha256').update(data).digest('hex')!==sum.toString().trim().split(/\s/)[0])throw Error('The download arrived damaged.');
 const dir=path.join(own,'uv');fs.mkdirSync(dir,{recursive:true});const file=path.join(own,name);fs.writeFileSync(file,data);
 const run=(exe,...a)=>{const p=spawnSync(exe,a,{windowsHide:true,encoding:'utf8',env:{...process.env,UV_PYTHON_INSTALL_DIR:path.join(own,'pythons'),UV_CACHE_DIR:path.join(own,'uv-cache')}});if(p.status!==0)throw Error((p.stderr||p.error?.message||exe+' stopped').trim().split('\n').pop())};
 run(win?path.join(process.env.SystemRoot||'C:\\Windows','System32','tar.exe'):'tar','-xf',file,'-C',dir);fs.rmSync(file);
 const uv=win?path.join(dir,'uv.exe'):path.join(dir,name.replace('.tar.gz',''),'uv');run(uv,'venv','--quiet','--clear','--no-config','--managed-python','--python','3.12',path.join(own,'py'));if(!works())throw Error('Python did not start.');
}
