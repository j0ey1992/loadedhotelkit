"""Turns the drawn pictures into the game's own furniture file, checks it, and lays out the pictures that a maker compares with the hotel's furniture."""
import json,struct,io,os,math
import numpy as np
from PIL import Image,ImageFilter,ImageEnhance,ImageColor,ImageDraw,ImageFont
H=os.path.dirname(os.path.abspath(__file__));LOOK=os.path.join(H,'..','look')
def edge(im,line,k0):
    """A soft darker line inside the outline, so a piece stands out from the floor."""
    a=im.getchannel('A');c=ImageEnhance.Contrast(ImageEnhance.Color(im.convert('RGB')).enhance(1.10)).enhance(1.05)
    if line:
        q=max(.5,k0/3);d=np.asarray(a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.6*q)),float)/255;n=2*round(5*q)+1
        thick=np.asarray(a.filter(ImageFilter.MinFilter(n)).filter(ImageFilter.MaxFilter(n+2)).filter(ImageFilter.GaussianBlur(2*q)),float)/255;k=1-.55*np.clip((1-d)*1.5,0,1)*(.25+.75*thick);c=Image.fromarray((np.asarray(c)*k[...,None]).astype(np.uint8))
    c.putalpha(a);return c
def trim(im,x,y,k):
    q=im.getchannel('A').point(lambda v:255 if v>3 else 0).getbbox();return q and (im.crop(q),x+q[0]/k,y+q[1]/k,k)
def shadow(im,x,y,k):
    a=np.asarray(im.convert('RGBA').getchannel('A'),float);h,w=a.shape;a=np.clip((a-10)*1.9,0,255);e=max(6,.10*min(h,w));u=lambda n:np.clip((np.minimum(np.arange(n),n-1-np.arange(n))-1)/e,0,1);s=lambda t:t*t*(3-2*t);a*=s(u(h))[:,None]*s(u(w))[None];a=np.where(a<1.5,0,a).astype(np.uint8);q=Image.fromarray(a).getbbox()
    if not q:return None
    q=(max(0,q[0]-1),max(0,q[1]-1),min(w,q[2]+1),min(h,q[3]+1));return Image.merge('RGBA',[Image.new('L',(w,h),0)]*3+[Image.fromarray(a)]).crop(q),x+q[0]/k,y+q[1]/k,k
def halo(im,x,y,k,gl):
    if not gl:return im,x,y
    l=min([x]+[g[0]-g[2] for g in gl]);t=min([y]+[g[1]-g[2] for g in gl]);r=max([x+im.width/k]+[g[0]+g[2] for g in gl]);b=max([y+im.height/k]+[g[1]+g[2] for g in gl]);W,h=int((r-l)*k)+1,int((b-t)*k)+1;Y,X=np.mgrid[0:h,0:W];al=np.zeros((h,W));co=np.zeros((h,W,3))
    for gx,gy,gr,c,s in gl:
        d=np.clip(1-np.hypot(X-(gx-l)*k,Y-(gy-t)*k)/(gr*k),0,1)**2.2*s;co+=d[...,None]*np.array(ImageColor.getrgb(c)[:3]);al+=d
    o=Image.fromarray(np.dstack([co/np.maximum(al,1e-6)[...,None],np.clip(al,0,.9)*255]).clip(0,255).astype(np.uint8),'RGBA');o.alpha_composite(im,(round((x-l)*k),round((y-t)*k)));return o,l,t
def mirror(ims,fp,rot):
    """The floor's reflection: each column turned over where the piece meets the floor."""
    l=int(min(p[1] for p in ims))-1;t=int(min(p[2] for p in ims))-1;w=int(max(p[1]+p[0].width/p[3] for p in ims))+2-l;h=int(max(p[2]+p[0].height/p[3] for p in ims))+2-t;A=Image.new('RGBA',(w,h))
    for im,x,y,k in ims:A.alpha_composite(im.resize((max(1,round(im.width/k)),max(1,round(im.height/k))),1),(max(0,round(x-l)),max(0,round(y-t))))
    s=np.asarray(A);L=70;a,b=(fp[1],fp[0]) if rot%4==2 else fp;tip=(a-b)*32;by=(a+b-1)*16;solid=s[...,3]>140;has=solid.any(0)
    if not has.any():return None
    low=np.where(has,h-1-solid[::-1].argmax(0),-1);X=np.arange(w);e=by-np.abs(X+l-tip)/2-t;foot=low.max();side=(np.abs(low-e)<10)[has].mean()>.55;o=np.zeros((h+L,w,4),float)
    for x in np.nonzero(has)[0]:
        q=low[x] if side and low[x]>e[x]-22 else -1 if side else foot-2
        if q<0:continue
        n=np.arange(1,L);r=q-n;v=(r>=0)&(r<h)&(q+n<h+L);f=1-n/L;o[(q+n)[v],x]=s[r[v],x];o[(q+n)[v],x,3]*=(f*f**.35)[v]
    return trim(Image.fromarray(o.astype(np.uint8),'RGBA').filter(ImageFilter.GaussianBlur(.9)),l,t,1)
def art(piece,src,dst):
    """Writes the game's file and returns its head and sheet."""
    m=json.load(open(os.path.join(src,'made.json')));K=m['dots'];parts={};op=lambda f:Image.open(os.path.join(src,f)).convert('RGBA')
    for key,ls in m['at'].items():
        im0=op(ls['0'][0]);drawn=edge(im0,not piece.get('flat'),K);body=[trim(im0,*ls['0'][1:])]
        if '1' in ls:
            a=np.minimum(np.asarray(op(ls['1'][0]).getchannel('A')),np.asarray(im0.getchannel('A')));c=drawn.copy();c.putalpha(Image.fromarray(a));p=trim(c,*ls['1'][1:])
            if p:parts[key+'|1']=p;body.append(p)
        im,x,y=halo(drawn,*ls['0'][1:],m['glow'].get(key,[]));parts[key+'|0']=trim(im,x,y,K);p=shadow(op(ls['2'][0]),*ls['2'][1:])
        if p:parts[key+'|2']=p
        p=mirror(body,piece['tiles'],int(key.split('|')[0]))
        if p:parts[key+'|r']=p
    W=max(max(p[0].width for p in parts.values())+4,int((sum((p[0].width+4)*(p[0].height+4) for p in parts.values())*1.15)**.5));x=y=row=0;fr={}
    for k in sorted(parts,key=lambda k:-parts[k][0].height):
        p=parts[k]
        if x+p[0].width+4>W:x=0;y+=row;row=0
        fr[k]=[x+2,y+2,p[0].width,p[0].height,round(p[1],2),round(p[2],2),p[3]];x+=p[0].width+4;row=max(row,p[0].height+4)
    s=Image.new('RGBA',(W,y+row));[s.paste(parts[k][0],tuple(fr[k][:2])) for k in fr];o=io.BytesIO();s.save(o,'WEBP',quality=92,method=4,alpha_quality=95);w,d=piece['tiles'];h={'fp':[w,d],'h':piece['height'],'size':list(s.size),'frames':fr,'spp':m['samples']}
    if piece.get('states',1)>1:h['states']=list(range(piece['states']))
    if any(k.endswith('|1') for k in fr):h['z']=[0,max(1500,(w+d-2)*1000+1500)]
    j=json.dumps(h).encode();open(dst,'wb').write(struct.pack('<I',len(j))+j+o.getvalue());return h,s
def load(f):
    b=open(f,'rb').read();l=struct.unpack('<I',b[:4])[0];return json.loads(b[4:4+l]),Image.open(io.BytesIO(b[4+l:])).convert('RGBA')
# ---------- the pictures to look at
def font(n):
    try:return ImageFont.load_default(n)
    except TypeError:return ImageFont.load_default()
def floor(o,z,ox,oy,w,d,c1,c2):
    D=ImageDraw.Draw(o)
    for x in range(w):
        for y in range(d):
            X,Y=ox+(x-y)*32*z,oy+(x+y)*16*z;D.polygon([(X,Y-16*z),(X+32*z,Y),(X,Y+16*z),(X-32*z,Y)],fill=c1 if (x+y)%2 else c2)
def stand(jobs,head,sheet,tx,ty,rot,z,state=0,guests=False):
    ox,oy=(tx-ty)*32,(tx+ty)*16;w,d=head['fp'][::-1] if rot%4==2 else head['fp']
    for l in '201':
        f=head['frames'].get(f'{rot}|{state}|{l}')
        if not f:continue
        im=sheet.crop((f[0],f[1],f[0]+f[2],f[1]+f[3])).resize((max(1,round(f[2]/f[6]*z)),max(1,round(f[3]/f[6]*z))),1)
        if l=='2':im.putalpha(im.getchannel('A').point(lambda v:v*48//255))
        jobs.append(((0 if l=='2' else 1,tx+ty,'201'.index(l)*10),im,f[4]+ox,f[5]+oy))
    if guests:
        for n,(i,j) in enumerate(sorted([(i,j) for i in range(w) for j in range(d)],key=sum)):
            g=Image.open(os.path.join(LOOK,'guests',f'{("boy","girl")[n%2]}-{rot}.png')).convert('RGBA').resize((round(128*z),round(128*z)),1);jobs.append(((1,tx+ty,15+n*.01),g,ox+(i-j)*32-64,oy+(i+j)*16-head['h']*32-96))
def paint(o,jobs,z,ox,oy):
    for _,im,x,y in sorted(jobs,key=lambda j:j[0]):o.alpha_composite(im,(max(0,round(ox+x*z)),max(0,round(oy+y*z))))
WOOD=('#8f7358','#87694f');PALE=('#d9d2c6','#cfc7b9');DARK=('#2b2a33','#26252d')
def turns(piece,h,s,out):
    """Every turn and state large, a seat empty and with guests."""
    rows=[(st,g) for st in range(piece.get('states',1)) for g in((False,True) if piece.get('seat') else (False,))];z=2.4;w,d=max(h['fp']),min(h['fp']);tw=round((w+d+1.6)*32*z);th=round(((w+d)*16+max(70,h['h']*32+(80 if piece.get('seat') else 50),max(-f[5] for k,f in h['frames'].items() if k[-1]=='0')+14))*z);o=Image.new('RGBA',(tw*4,th*len(rows)),'#1c1b22')
    for r,(st,g) in enumerate(rows):
        for c,rot in enumerate((4,2,0,6)):
            a,b=h['fp'][::-1] if rot%4==2 else h['fp'];t=Image.new('RGBA',(tw,th),WOOD[0]);ox,oy=tw/2-(a-b)*16*z,th-(a+b-.4)*16*z;floor(t,z,ox-0,oy,a,b,*WOOD);J=[];stand(J,h,s,0,0,rot,z,st,g);paint(t,J,z,ox,oy);D=ImageDraw.Draw(t);D.text((10,8),{4:'front',2:'front, turned',0:'back',6:'back, turned'}[rot]+(f', state {st}' if len(range(piece.get("states",1)))>1 else ''),fill='#fff',font=font(20));o.paste(t,(c*tw,r*th))
    o.convert('RGB').save(out)
def beside(piece,h,s,out):
    """The piece in a row with the hotel's own, twice the size guests see on a computer, on three floors."""
    ours=[load(os.path.join(LOOK,'ours',f)) for f in sorted(os.listdir(os.path.join(LOOK,'ours'))) if f.endswith('.art')];z=2;W,Hh=1500,470;o=Image.new('RGBA',(W,3*Hh));seat=bool(piece.get('seat'))
    same=[q for q in ours if bool(q[0].get('z'))==seat];other=[q for q in ours if bool(q[0].get('z'))!=seat];row=[same[0],(h,s),same[1],other[0]]
    for r,(name,c) in enumerate((('wood',WOOD),('pale stone',PALE),('a dark hall',DARK))):
        t=Image.new('RGBA',(W,Hh),c[0]);oy=300;floor(t,z,W/2-32*z*0,oy-16*16*z,18,18,*c);J=[];at=150
        for a,b in row:
            f=[v for k,v in a['frames'].items() if k in('4|0|0','4|0|1')];l=min(v[4] for v in f);R=max(v[4]+v[2]/v[6] for v in f);n=[];st=1 if r==2 and 1 in(a.get('states') or []) else 0;stand(n,a,b,0,0,4,z,st);dx=at/z-l;low=(a['fp'][0]+a['fp'][1]-1)*8;J+=[((k[0],0,k[2]),im,x+dx,y-low) for k,im,x,y in n]
            if a is h:mid=at+(R-l)*z/2
            at+=(R-l)*z+70
        paint(t,J,z,0,oy);D=ImageDraw.Draw(t);D.polygon([(mid,oy+92),(mid-10,oy+110),(mid+10,oy+110)],fill='#ffcf5a',outline='#222');D.text((14,Hh-32),f'on {name}: yours has the arrow, the others are the hotel\'s'+(', lamps switched on' if r==2 else ''),fill='#fff' if r!=1 else '#222',font=font(18));o.paste(t,(0,Hh*r))
    o.convert('RGB').save(out)
def icon(h,s,out):
    f=h['frames']['4|0|0'];im=s.crop((f[0],f[1],f[0]+f[2],f[1]+f[3]));k=min(400/im.width,400/im.height,1.6);im=im.resize((round(im.width*k),round(im.height*k)),1);o=Image.new('RGBA',(480,480),'#141318');o.alpha_composite(im,((480-im.width)//2,(480-im.height)//2));o.convert('RGB').save(out)
# ---------- what can be measured
def busy(h,s):
    """How much there is to see inside the outline: seams, folds, edges, highlights. A plain block scores low."""
    f=h['frames']['4|0|0'];im=s.crop((f[0],f[1],f[0]+f[2],f[1]+f[3]));k=2/f[6];im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),1);a=np.asarray(im,float);L=a[...,:3]@[.3,.59,.11];m=np.asarray(im.getchannel('A').filter(ImageFilter.MinFilter(7)))>250
    if m.sum()<50:return 0,0
    g=np.hypot(*np.gradient(L));return round(float((g[m]>5).mean()*100),1),round(float(np.percentile(L[m],97)-np.percentile(L[m],3)),1)
def cut(h,s):
    w=0
    for k,v in h['frames'].items():
        if k.endswith('|2'):a=np.asarray(s.crop((v[0],v[1],v[0]+v[2],v[1]+v[3])))[...,3];w=max(w,int(max(a[0].max(),a[-1].max(),a[:,0].max(),a[:,-1].max())))
    return w>2
def faults(piece,made,h,s,size):
    """(what must be repaired, what to look at again)"""
    bad=[];see=[];w,d=piece['tiles'];x0,y0,z0,x1,y1,z1=made['size'];want={f'{r}|{t}|0' for r in(0,2,4,6) for t in range(piece.get('states',1))}
    if made['dots']<3 or made['samples']<24:bad.append('this is a quick draft: run "show" for the finished pictures')
    if want-set(h['frames']):bad.append('not every turn and state is drawn')
    if z0<-.02:bad.append(f'something goes {abs(z0):.2f} into the floor')
    if z0>.03:bad.append(f'it floats {z0:.2f} above the floor')
    if x1-x0>w+.12 or y1-y0>d+.12:bad.append(f'it is {x1-x0:.2f} by {y1-y0:.2f} tiles, but takes {w} by {d}: it would run into its neighbours')
    if x1-x0<w*.45 and y1-y0<d*.45:see.append('it fills less than half of its tiles: make it bigger, small things vanish on a phone')
    if z1>4.2:bad.append('it is higher than a room')
    for n,t in enumerate(made.get('seats',[])):
        if t is None:bad.append(f'seat {n+1}: there is no cushion in the middle of that tile')
        elif abs(t-piece['height']*.8165)>.07:bad.append(f'seat {n+1}: the cushion is at {t:.2f} but the guest sits at {piece["height"]*.8165:.2f}; make "height" {t/.8165:.2f} or move the cushion')
    if piece.get('seat') and not any(k.endswith('|1') for k in h['frames']):see.append('nothing of this seat ever stands in front of a guest. Right for a stool, wrong for a chair with a back or arms')
    if cut(h,s):bad.append('the shadow is cut off at an edge')
    if size>900_000:bad.append(f'the file is {size//1000} KB; 900 is the most')
    q,c=busy(h,s)
    if q<22:see.append(f'very plain ({q}, ours have 34 and more): add what the real object has, such as seams, piping, legs, a frame, a second material')
    if c<70:see.append(f'little light and dark in it ({c}, ours have 76 to 166): use materials that differ, or a darker base')
    return bad,see
