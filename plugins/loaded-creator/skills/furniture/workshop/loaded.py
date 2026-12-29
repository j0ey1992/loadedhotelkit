"""Loaded Hotel furniture, from an idea to a finished package. Works the same in a terminal, in Claude Code and Codex, on your computer or in their cloud.

  python loaded.py start             fetches what is needed, once (use it as the setup command of a cloud machine)
  python loaded.py new <name> [--like sofa|lamp|table|plant]   a new piece in furniture/<name>, started from an example
  python loaded.py draft <name>      one quick picture, front and back, while you shape it (seconds)
  python loaded.py show <name>       the finished drawing: every turn, guests on the seats, beside the hotel's own furniture
  python loaded.py check <name>      what still has to be repaired
  python loaded.py model <name>      the same piece as a model for your rooms and games: assets/<name>.glb, with its line for world.json
  python loaded.py room [--draft]          paints the walls and floor of your room or game from room/design.py
  python loaded.py run <file.py> [words]   runs a Blender script of your own, for models in rooms, games and characters
  python loaded.py pack <name>       one ZIP to send to the hotel, only when the check is clean

Any Python 3.9 or newer will do. The first start fetches Blender as a Python package, once, into .cache/loaded-creator in
the home folder (or into LOADED_HOME): 370 MB to fetch, 750 MB on the disk. Nothing else on the computer changes.
Whoever has Blender 4.3 or newer already can name its program in LOADED_BLENDER; then nothing is fetched. It needs Pillow.
"""
import sys,os,re,json,shutil,zipfile,argparse,time,subprocess
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H);EX=os.path.join(H,'..','examples')
NEEDS=['bpy==4.5.18','pillow==13.0.0','numpy==1.26.4']
def blender(file,words=(),**k):
    """Runs a script inside Blender: the maker's own one, or the kit's."""
    own=os.environ.get('LOADED_BLENDER');words=list(words)
    if own and not shutil.which(own):stop(f'LOADED_BLENDER names {own}, and that is not a program')
    return subprocess.run([own,'-b','--factory-startup','--python-exit-code','1','--python',file,'--',*words] if own else [home(),file,*words],**k).returncode
def home():
    """The kit's own Python with Blender in it, made once. It is made here and not by "uv run": the Blender package carries a wrong label, so uv would install it again at every start."""
    d=os.path.join(os.environ.get('LOADED_HOME') or os.path.join(os.path.expanduser('~'),'.cache','loaded-creator'),'blender-4.5.18');py=os.path.join(d,'Scripts','python.exe') if os.name=='nt' else os.path.join(d,'bin','python');ok=os.path.join(d,'ready')
    if os.path.isfile(ok):return py
    os.makedirs(os.path.dirname(d),exist_ok=True);lock=d+'.lock';t=time.time()
    while True:  # several pieces started at once: one installs, the others wait
        try:os.mkdir(lock);break
        except FileExistsError:
            if os.path.isfile(ok):return py
            if time.time()-t>900:stop(f'another start seems stuck. Remove {lock} and try again')
            time.sleep(1)
    try:
        if os.path.isfile(ok):return py
        print('First start: fetching Blender, about 370 MB. This happens once.',flush=True);shutil.rmtree(d,ignore_errors=True);env={**os.environ,'UV_LINK_MODE':'copy'};run=lambda *c:subprocess.run(c,check=True,env=env)
        try:
            uv=[shutil.which('uv')]
            if not uv[0]:  # uv fetches the right Python by itself, so any Python on the computer will do
                own=os.path.join(os.path.dirname(d),'uv');uv=[sys.executable,'-m','uv'];env['PYTHONPATH']=own
                if not os.path.isdir(os.path.join(own,'uv')):fetch_uv(own)
            run(*uv,'venv','-q','--python','3.11',d);run(*uv,'pip','install','-q','--python',py,*NEEDS)
            libraries(py)
        except(subprocess.CalledProcessError,OSError):shutil.rmtree(d,ignore_errors=True);stop('Blender could not be fetched. The machine must be allowed to reach pypi.org, files.pythonhosted.org and github.com. If it is, install uv first: https://docs.astral.sh/uv')
        open(ok,'w').write('ok');return py
    finally:os.rmdir(lock)
class quiet:
    """Blender writes a line for every step. They go to out/blender.log; only our own lines are shown."""
    def __init__(s,f):s.f=f
    def __enter__(s):sys.stdout.flush();s.o=os.dup(1);n=os.open(s.f,os.O_WRONLY|os.O_CREAT|os.O_TRUNC);os.dup2(n,1);os.close(n);return lambda t:os.write(s.o,(t+'\n').encode())
    def __exit__(s,*e):sys.stdout.flush();os.dup2(s.o,1);os.close(s.o)
def fetch_uv(to):
    """uv's own package from pypi.org, checked against the checksum listed there. Works on computers without pip."""
    import urllib.request,hashlib,platform,io
    m=platform.machine().lower();m={'amd64':'x86_64','arm64':'aarch64'}.get(m,m);musl=sys.platform=='linux' and platform.libc_ver()[0]!='glibc'
    fit={'win32':lambda n:n.endswith('win_arm64.whl' if m=='aarch64' else 'win_amd64.whl'),'darwin':lambda n:'macosx' in n and n.endswith('arm64.whl' if m=='aarch64' else 'x86_64.whl')}.get(sys.platform,lambda n:('musllinux' if musl else 'manylinux') in n and n.endswith(m+'.whl'))
    d=json.load(urllib.request.urlopen('https://pypi.org/pypi/uv/json',timeout=60));w=next((x for x in d['urls'] if fit(x['filename'])),None)
    if not w:raise OSError('no uv for this computer')
    b=urllib.request.urlopen(w['url'],timeout=300).read()
    if hashlib.sha256(b).hexdigest()!=w['digests']['sha256']:raise OSError('uv arrived damaged')
    os.makedirs(to,exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(b)) as z:
        for n in z.namelist():
            o=n.split('.data/scripts/')[-1] if '.data/scripts/' in n else n;o=os.path.join('bin',o) if o!=n else o;p=z.extract(n,to)
            if o!=n:os.makedirs(os.path.join(to,'bin'),exist_ok=True);shutil.move(p,os.path.join(to,o));os.chmod(os.path.join(to,o),0o755)
LIBS=['libsm6','libice6','libgl1','libopengl0','libegl1','libxi6','libxrender1','libxfixes3','libxxf86vm1','libxkbcommon0']
def libraries(py):
    """Bare Linux machines lack a few system libraries that Blender opens at its start."""
    t=lambda:subprocess.run([py,'-c','import bpy'],capture_output=True,text=True)
    q=t()
    if not q.returncode:return
    if sys.platform=='linux' and hasattr(os,'geteuid') and os.geteuid()==0 and shutil.which('apt-get'):
        print('Adding the system libraries Blender needs.',flush=True)
        for c in(['apt-get','update','-qq'],['apt-get','install','-y','-qq','--no-install-recommends',*LIBS]):subprocess.run(c,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        q=t()
        if not q.returncode:return
    stop('Blender is here but cannot start: '+(q.stderr.strip().splitlines() or ['no reason given'])[-1]+('\nOn Debian or Ubuntu this helps: sudo apt-get install '+' '.join(LIBS) if sys.platform=='linux' else ''))
INSIDE=os.environ.get('LOADED_INSIDE')=='1'
KEEP={'.py','.blend','.glb','.png','.jpg','.md','.json'}
def stop(t):sys.exit('STOP: '+t)
def read(name):
    d=os.path.join(ROOT,name);f=os.path.join(d,'piece.json')
    if not os.path.isfile(f):stop(f'there is no {f}. Start with: new {name}')
    try:p=json.load(open(f,encoding='utf8'))
    except ValueError as e:stop(f'piece.json cannot be read: {e}')
    if p.get('id')!=name or not re.fullmatch(r'[a-z][a-z0-9-]{2,39}',name):stop('"id" in piece.json must be the folder\'s name: small letters, numbers and dashes')
    t=p.get('tiles');num=lambda v:isinstance(v,(int,float)) and not isinstance(v,bool)
    if not(isinstance(t,list) and len(t)==2 and all(isinstance(v,int) and 1<=v<=6 for v in t)):stop('"tiles" must be two whole numbers from 1 to 6: width and depth')
    if not num(p.get('height')) or not .05<=p['height']<=5:stop('"height" must be a number from 0.05 to 5: for a seat the top of the cushion, for a table its top')
    if p.get('states',1) not in(1,2,3,4):stop('"states" must be 1 to 4')
    if not isinstance(p.get('title'),str) or not 3<=len(p['title'].strip())<=40:stop('"title" must be 3 to 40 letters')
    if not isinstance(p.get('line',''),str) or len(p.get('line',''))>40:stop('"line" is the name of the set it belongs to, 40 letters at most')
    return d,p
def keep(p,a,picture,ready=False):
    from progress import keep as go;go(a.name,'furniture',p['title'].strip(),picture,p.get('line','').strip(),ready)
def new(a):
    d=os.path.join(ROOT,a.name)
    if not re.fullmatch(r'[a-z][a-z0-9-]{2,39}',a.name):stop('a name has small letters, numbers and dashes, such as velvet-sofa')
    if os.path.exists(d):stop(f'{d} is there already')
    shutil.copytree(os.path.join(EX,a.like),d,ignore=shutil.ignore_patterns('out','__pycache__'));f=os.path.join(d,'piece.json');p=json.load(open(f,encoding='utf8'));p.update(id=a.name,title=a.name.replace('-',' ').capitalize());json.dump(p,open(f,'w',encoding='utf8'),indent=1);print(f'Made {d}. Shape it in design.py, then: draft {a.name}')
def draw(a,dots,samples,turns):
    d,p=read(a.name);out=os.path.join(d,'out');src=os.path.join(out,'raw');shutil.rmtree(src,ignore_errors=True);from studio import draw as go;import pack
    t=time.time();os.makedirs(out,exist_ok=True)
    with quiet(os.path.join(out,'blender.log')) as say:made=go(os.path.abspath(d),p,os.path.abspath(src),dots,samples,turns,say)
    f=os.path.join(out,a.name+'.art');h,s=pack.art(p,src,f);return d,p,out,made,h,s,f,round(time.time()-t)
def draft(a):
    d,p,out,made,h,s,f,t=draw(a,2,12,(4,0));import pack
    from PIL import Image
    z=3;fr=h['frames'];J=[];n=p.get('states',1)
    l=min(v[4] for k,v in fr.items() if k[-1] in'01')-14;u=min(v[5] for k,v in fr.items() if k[-1] in'01')-14;r=max(v[4]+v[2]/v[6] for k,v in fr.items() if k[-1] in'01')+30;b=max(v[5]+v[3]/v[6] for k,v in fr.items() if k[-1] in'01')+22
    if p.get('seat'):u=min(u,-h['h']*32-84);l=min(l,-50);r=max(r,50)
    seat=bool(p.get('seat'));views=[(4,i,False) for i in range(n)]+([(4,0,True)] if seat else [])+[(0,n-1,seat)];W,H_=round((r-l)*z),round((b-u)*z);o=Image.new('RGBA',(W*len(views),H_))
    for i,(rot,st,g) in enumerate(views):J=[];pack.stand(J,h,s,0,0,rot,z,st,g);c=Image.new('RGBA',(W,H_),'#8f7358');pack.paint(c,J,z,-l*z,-u*z);o.paste(c,(i*W,0))
    g=os.path.join(out,'draft.png');o.convert('RGB').save(g);pack.icon(h,s,os.path.join(out,'icon.png'));keep(p,a,g);print(f'{t} s. LOOK AT {os.path.abspath(g)} (front, then the back)')
def show(a):
    d,p,out,made,h,s,f,t=draw(a,3,24,(4,2,0,6));import pack
    pack.turns(p,h,s,os.path.join(out,'turns.png'));pack.beside(p,h,s,os.path.join(out,'beside.png'));pack.icon(h,s,os.path.join(out,'icon.png'));keep(p,a,os.path.join(out,'beside.png'));print(f'{t} s. LOOK AT ALL THREE: turns.png, beside.png and icon.png in {os.path.abspath(out)}');return verdict(a)
def room(a):
    if not os.path.isfile('world.json'):stop('run this in the folder with world.json')
    d='room'
    if not os.path.isfile(os.path.join(d,'design.py')):
        shutil.copytree(os.path.join(EX,'..','rooms','listening-room'),d,ignore=shutil.ignore_patterns('*.jpg','out'));print('Made room/design.py from the example. Make it your own room, then run this again.');return
    from room import paint;t=time.time();os.makedirs(os.path.join(d,'out'),exist_ok=True)
    with quiet(os.path.join(d,'out','blender.log')) as say:f,n=paint(os.getcwd(),os.path.abspath(d),a.draft,say)
    print(f'{round(time.time()-t)} s, {n//1024} KB. LOOK AT {f}, then at the whole room in the preview.'+(' This was a draft: run it without --draft before packing.' if a.draft else ''))
def model(a):
    d,p=read(a.name);from model import make;t=time.time();os.makedirs(os.path.join(d,'out'),exist_ok=True);os.makedirs('assets',exist_ok=True);f=os.path.join('assets',a.name+'.glb')
    with quiet(os.path.join(d,'out','blender.log')) as say:e,faces=make(os.path.abspath(d),p,os.path.abspath(f),a.state,a.faces)
    print(f'{round(time.time()-t)} s, {faces} triangles, {os.path.getsize(f)//1024} KB: {os.path.abspath(f)}\nPut it in "objects" of world.json with your own id, x, y and rot (4 and 2 face us):\n'+json.dumps(e,ensure_ascii=False))
def verdict(a):
    d,p=read(a.name);import pack;out=os.path.join(d,'out');f=os.path.join(out,a.name+'.art')
    if not os.path.isfile(f):stop('not drawn yet: run "show" first')
    if any(os.path.getmtime(os.path.join(d,n))>os.path.getmtime(f)+1 for n in os.listdir(d) if os.path.splitext(n)[1] in KEEP):print('REPAIR: the design changed after the last "show": run it again');return 1
    h,s=pack.load(f);bad,see=pack.faults(p,json.load(open(os.path.join(out,'raw','made.json'))),h,s,os.path.getsize(f));print(f'light and dark {pack.busy(h,s)[1]}, detail {pack.busy(h,s)[0]}, file {os.path.getsize(f)//1024} KB')
    for b in bad:print('REPAIR: '+b)
    for b in see:print('LOOK AGAIN: '+b)
    if not bad:print('Nothing broken. Now judge the pictures yourself: a clean check does not make a good piece.')
    return len(bad)
def pack_(a):
    d,p=read(a.name)
    if verdict(a):stop('repair these first')
    if p.get('own_work') is not True:stop('set "own_work" to true in piece.json when the shape, every picture and every model in it is your own work, with no brand, character or design of somebody else')
    if not isinstance(p.get('maker'),str) or len(p['maker'].strip())<2:stop('put your hotel name in "maker" in piece.json')
    os.makedirs('send',exist_ok=True);z=os.path.join('send',a.name+'.zip');out=os.path.join(d,'out')
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as q:
        for r,ds,fs in os.walk(d):
            ds[:]=[x for x in ds if x not in('out','__pycache__') and not x.startswith('.')]
            for f in sorted(fs):
                if os.path.splitext(f)[1] in KEEP and not f.startswith('.'):q.write(os.path.join(r,f),'source/'+os.path.relpath(os.path.join(r,f),d).replace(os.sep,'/'))
        q.write(os.path.join(d,'piece.json'),'piece.json');q.write(os.path.join(out,a.name+'.art'),'piece.art')
        for f in('turns.png','beside.png','icon.png'):q.write(os.path.join(out,f),f)
    n=os.path.getsize(z)
    if n>8*1024*1024:os.remove(z);stop(f'the package is {n/2**20:.1f} MB; 8 is the most')
    keep(p,a,os.path.join(out,'beside.png'),True)
    print(f'Ready: {os.path.abspath(z)} ({n//1024} KB). Send it at https://loadedhotel.com/creators/send')
if __name__=='__main__':
    A=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter);A.add_argument('--folder',default='furniture',help='where the pieces are');B=A.add_subparsers(dest='what',required=True)
    B.add_parser('start');q=B.add_parser('run');q.add_argument('file');q.add_argument('words',nargs=argparse.REMAINDER)
    for n in('new','draft','show','check','pack'):
        q=B.add_parser(n);q.add_argument('name')
        if n=='new':q.add_argument('--like',default='table',choices=sorted(x for x in os.listdir(EX) if os.path.isdir(os.path.join(EX,x))))
    q=B.add_parser('model');q.add_argument('name');q.add_argument('--state',type=int,default=0);q.add_argument('--faces',type=int,default=12000,help='triangles at most')
    q=B.add_parser('room');q.add_argument('--draft',action='store_true')
    a=A.parse_args(sys.argv[sys.argv.index('--')+1:] if INSIDE and '--' in sys.argv else None);ROOT=a.folder
    if a.what=='start':os.environ.get('LOADED_BLENDER') or home();print('Ready. Make a piece with: new <name>');sys.exit()
    if a.what=='run':w=a.words[1:] if a.words[:1]==['--'] else a.words;sys.exit(blender(a.file,w if os.environ.get('LOADED_BLENDER') or not w else ['--',*w]))
    if a.what!='new' and not INSIDE:sys.exit(blender(os.path.abspath(__file__),sys.argv[1:],env={**os.environ,'LOADED_INSIDE':'1'}))
    todo={'new':new,'draft':draft,'show':show,'check':verdict,'pack':pack_,'room':room,'model':model}[a.what]
    if not INSIDE:sys.exit(todo(a) or 0)
    from progress import leave
    leave(lambda:todo(a))
