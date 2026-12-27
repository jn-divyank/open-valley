# Turns the rendered valley into headset layers: near walls, far mountains, sky, moon, islands, reflections, waterfall paths.
# usage: far.py <scratch> <out> <W> dir:x0:x1:y0:y1 ... -- dir:x0:x1:y0:y1:W2   (valley pieces, then the islands render)
import sys; S,OUT,W=sys.argv[1],sys.argv[2],int(sys.argv[3]); sys.path.insert(0,S+'/bl/py')
import numpy as np, json, gzip
from PIL import Image; from scipy.ndimage import map_coordinates as mc, gaussian_filter as g, uniform_filter as uf, zoom, median_filter, minimum_filter
k=sys.argv.index('--'); BG=sys.argv[4:k]; ISR=sys.argv[k+1]; EX=1.5; T=S+'/near/lay'; Ht=round(W*66/360); ENC=2.0
tone=lambda c:np.clip((c*EX*(2.51*c*EX+.03))/(c*EX*(2.43*c*EX+.59)+.14),0,1)**(1/2.2)
def piece(s): d,x0,x1,y0,y1=s.split(':')[:5]; return np.load(f'{S}/far/{d}/clean.npy').astype(np.float32),np.load(f'{S}/far/{d}/Depth.npy')[...,0].astype(np.float32),float(x0),float(x1),float(y0),float(y1)
A=np.zeros((Ht,W,4),np.float32); Z=np.full((Ht,W),1e5,np.float32)
for s in BG:
    a,z,x0,x1,y0,y1=piece(s); 
    if a.shape[1]==W: A[:],Z[:]=a[:Ht],z[:Ht]; continue
    X=round(x0*W); w=min(a.shape[1],W-X); A[:min(Ht,a.shape[0]),X:X+w]=a[:Ht,:w]; Z[:min(Ht,a.shape[0]),X:X+w]=z[:Ht,:w]
el=np.radians(-2+66*(np.arange(Ht)+.5)/Ht)[:,None]; az=(2*np.pi*(np.arange(W)+.5)/W)[None,:]; Z=np.where(A[...,3]>.02,np.minimum(Z,3e4),3e4)
nz=np.random.default_rng(4); f1=lambda s:(lambda q:q/q.std())(g(nz.standard_normal((Ht//4+1,W//4)),(s/3,s),mode='wrap')); wisp=zoom(f1(W/160),4,order=1)[:Ht,:W]+.6*zoom(f1(W/420),4,order=1)[:Ht,:W]
def air(c,a,Z,Y): # distance haze, low mist over the water, and a warmer lift where the sun side glows
    fo=(1-np.exp(-np.maximum(np.minimum(Z,2e4)-150,0)/9000)-.0)[...,None]*a; F=np.array([.46,.40,.53],np.float32)*.80; c=c*(1-fo*.9)+F*fo; m=np.clip((1-np.exp(-np.maximum(Z-120,0)/1500))*np.exp(-np.maximum(Y,0)/(20+Z*.022))*(.62+.22*wisp),0,.8)[...,None]*a; return c*(1-m)+np.array([.55,.47,.55],np.float32)*m
LF=lambda c,a:c*(1+1.7*np.exp(-(c.mean(-1,keepdims=True)/np.maximum(a,.02))/.062)) # open up the shadows
Y=8+Z*np.sin(el); a=A[...,3:4]; A[...,:3]=LF(A[...,:3],a); C=air(A[...,:3],a,Z,Y); TH=2200.; nr=(Z<TH)
def fill(c,m,n=11): # push-pull: carry known colours into the unknown
    st=[(c*m[...,None],m.astype(np.float32))]
    for _ in range(n):
        q,w=st[-1]; h,wd=q.shape[:2]
        if min(h,wd)<4: break
        q=q[:h//2*2,:wd//2*2]; w=w[:h//2*2,:wd//2*2]; st.append((q.reshape(h//2,2,wd//2,2,-1).sum((1,3)),w.reshape(h//2,2,wd//2,2).sum((1,3))))
    q,w=st[-1]; r=q/np.maximum(w,1e-6)[...,None]
    for q,w in st[-2::-1]: up=zoom(r,(q.shape[0]/r.shape[0],q.shape[1]/r.shape[1],1),order=1,grid_mode=True,mode='nearest'); t=np.minimum(w,1)[...,None]; r=np.where(t>.999,q/np.maximum(w,1e-6)[...,None],up*(1-t)+q)
    return r
def out8(n,c,al=None): im=(tone(np.maximum(c,0))*255+.5+(nz.random(c.shape[:2])[...,None]-.5)*.6).clip(0,255).astype(np.uint8)[::-1]; im=np.dstack([im,(np.clip(al,0,1)*255+.5).astype(np.uint8)[::-1]]) if al is not None else im; Image.fromarray(im).save(f'{T}/{n}.png',compress_level=1)
un=lambda c,a:c/np.maximum(a,.02)
nm=nr&(a[...,0]>.02); solidN=nr&(a[...,0]>.93); an=np.where(nr,a[...,0],0); kN=fill(un(C,a),solidN); cn=np.where((an>.93)[...,None],un(C,a),np.where((an>.02)[...,None],un(C,a)*.5+kN*.5,kN)); out8('far_near',cn,an)
fm=~nr&(a[...,0]>.93); af=np.where(~nr,a[...,0],0); hid=minimum_filter((~solidN).astype(np.uint8),5)==0; ef=fill(np.where(~nr,a[...,0],0)[...,None],~hid&~(nr&(a[...,0]>.02)))[...,0]; af=np.where(~nr,af,np.clip((ef-.5)*3+.5,0,1)); kF=fill(un(C,a),fm); cf=np.where(fm[...,None],un(C,a),kF); out8('far_far',cf,af)
# depth grids: one value per cell corner, smooth inside each layer
GW,GH=384,72; meta=dict(gw=GW,gh=GH,eye=8,layers=[])
def grid(m,lo,hi):
    zz=np.where(m,Z,0); sy,sx=Ht/(GH),W/GW; num=uf(zz.astype(np.float64),(max(3,int(sy)),max(3,int(sx))),mode=('nearest','wrap')); den=uf(m.astype(np.float64),(max(3,int(sy)),max(3,int(sx))),mode=('nearest','wrap')); q=np.where(den>.02,num/np.maximum(den,1e-6),0); ys=np.clip((np.arange(GH+1)*sy).astype(int),0,Ht-1); xs=(np.arange(GW)*sx).astype(int)%W; G=q[ys][:,xs]; K=G>0; G=fill(G[...,None].astype(np.float32),K)[...,0]; e=np.degrees(el[ys,0]); i0=np.argmax(e>.35); G[:i0]=G[i0]; G=np.clip(G,lo,hi); return np.c_[G,G[:,:1]]
G1=grid(nm,120,TH*1.1); G2=grid(~nr&(a[...,0]>.5),TH*.9,2.4e4); q16=lambda G:(np.log(G/100)/np.log(300)*65535).clip(0,65535).astype(np.uint16); # which cells hold any picture at all; far cells more than about 9 degrees behind a solid wall can never come into view from the island
def cells(al,cut=None):
    ys=(np.arange(GH+1)*Ht/GH).astype(int); xs=(np.arange(GW+1)*W/GW).astype(int); mx=np.maximum.reduceat(np.maximum.reduceat(al,ys[:-1],0),xs[:-1],1)>.02; mx=mx|np.roll(mx,1,1)|np.roll(mx,-1,1); mx[1:]|=mx[:-1].copy(); mx[:-1]|=mx[1:].copy(); return mx
sol=np.minimum.reduceat(np.minimum.reduceat(solidN.astype(np.uint8),(np.arange(GH)*Ht/GH).astype(int),0),(np.arange(GW)*W/GW).astype(int),1); deep=minimum_filter(np.pad(sol,((10,0),(0,0)),mode='edge'),(21,21),mode=('nearest','wrap'))[10:]>0
C1,C2=cells(an),cells(af)&~deep; print('cells used: near',round(float(C1.mean()),2),'far',round(float(C2.mean()),2)); open(OUT+'/far.bin','wb').write(gzip.compress(q16(G1).tobytes()+q16(G2).tobytes()+C1.astype(np.uint8).tobytes()+C2.astype(np.uint8).tobytes(),9,mtime=0))
# sky
sk=np.load(S+'/far/sky8.npy').astype(np.float32); sh,sw=sk.shape[:2]; SW,SH=4096,1024
def skyat(E,Az): return np.stack([mc(sk[...,c],[E/np.pi*(sw/2)+int(sw/2*.03),((Az+np.radians(160.7))/(2*np.pi)%1)*sw],order=1,mode='nearest') for c in range(3)],-1)*.30
E,Az=np.meshgrid((np.arange(SH)+.5)/SH*np.pi/2,(np.arange(SW)+.5)/SW*2*np.pi,indexing='ij'); sky=skyat(E,Az); dirs=lambda E,A:np.stack([np.sin(A)*np.cos(E),np.sin(E),-np.cos(A)*np.cos(E)],-1)
mp=np.asarray(Image.open(S+'/hdr/moon2k.jpg').convert('RGB'),np.float32)/255; mp=mp**2.2; Mh,Mw=mp.shape[:2]; SUN=dirs(np.radians(28),np.radians(48))
moons=[(196,41,8.5,.0,1.0),(224.5,50.5,1.7,2.1,.8)]
def moon(E,Az,s): # full-ish daytime moon: its light adds to the blue air in front of it, thick cloud hides it
    d=dirs(E,Az); al=np.zeros(E.shape,np.float32)
    for ma,me,mr,spin,br in moons:
        m=dirs(np.radians(me),np.radians(ma)); R=np.radians(mr); up=np.array([0,1,0.]); rt=np.cross(m,up)*-1; rt/=np.linalg.norm(rt); u2=np.cross(m,rt); u2*=np.sign(u2[1]); c=d@m; x=(d@rt)/np.sin(R); y=(d@u2)/np.sin(R); r2=x*x+y*y; ins=(c>0)&(r2<1.02)
        if not ins.any(): continue
        zc=np.sqrt(np.clip(1-r2,0,1)); a0=np.radians(24)+spin; X=x*np.cos(a0)+y*np.sin(a0); Yy=-x*np.sin(a0)+y*np.cos(a0); lon=np.arctan2(X,zc)+spin*.6; lat=np.arcsin(np.clip(Yy,-1,1)); tx=np.stack([mc(mp[...,k],[(.5-lat/np.pi)*Mh-.5,((lon/(2*np.pi)+.5)%1)*Mw-.5],order=1,mode='grid-wrap') for k in range(3)],-1); n=x[...,None]*rt+y[...,None]*u2-zc[...,None]*m; L=np.array([-.42,.52,0])[0]*rt+.40*u2-.80*m; L/=np.linalg.norm(L); nl=np.clip(n@L,0,1)**.62; cl=s.max(-1); sat=(s[...,2]-s[...,0])/np.maximum(cl,1e-3); cloud=np.clip((.42-sat)/.42,0,1)*np.clip((cl-.18)/.35,0,1); w=np.clip((1-np.sqrt(np.maximum(r2,0)))*np.sin(R)/max(1e-6,np.abs(np.diff(E[:2,0]))[0])/1.6,0,1)*ins; t=(tx/.16-1)*1.25+1; add=np.clip(t,.12,2.2)*nl[...,None]*np.array([.40,.37,.385])*br; s=s+add*(w*(1-.55*cloud))[...,None]; al=np.maximum(al,w)
    return s,al
skm,_=moon(E,Az,sky.copy()); out8('sky',sky)
cards=[]
for i,(ma,me,mr,_,_) in enumerate(moons): n=1024 if i==0 else 256; hw=np.radians(mr*1.08); e,z_=np.meshgrid(np.linspace(-hw,hw,n)+np.radians(me),np.linspace(-hw,hw,n)/np.cos(np.radians(me))+np.radians(ma),indexing='ij'); s,al=moon(e,z_,skyat(e,z_)); out8(f'moon{i}',s,al); cards.append(dict(az=ma,el=me,hw=float(np.degrees(hw)),haz=float(np.degrees(hw)/np.cos(np.radians(me)))))
meta['moons']=cards
# islands: one tile each
IL=[(185,410,112,52),(201,760,236,72),(166,660,250,36),(215,480,74,21),(176,1200,470,66),(229,400,128,17),(193,1000,392,38),(157,880,400,28)]
b,zb,x0,x1,y0,y1=piece(ISR); W2=int(ISR.split(':')[5]); bh,bw=zb.shape; ba=b[...,3:4]; bz=np.where(ba[...,0]>.02,zb,1e4); be=np.radians(-2+66*(y0+(np.arange(bh)+.5)/bh*(y1-y0)))[:,None]; wis=wisp; wisp=np.zeros((bh,bw),np.float32); bc=air(LF(b[...,:3],ba),ba,bz,8+bz*np.sin(be)); wisp=wis; tiles=[]; bcu=un(bc,ba)
for i,(ia,idst,alt,R) in enumerate(IL):
    ce=np.degrees(np.arctan2(alt-8,idst)); hw=np.degrees(np.arctan2(R*1.75,np.hypot(idst,alt))); d3=np.hypot(idst,alt-8); lo,hi=ce-hw*1.55,ce+hw*.95; xa=ia/360; hx=hw/np.cos(np.radians(ce))/360; X0,X1=int((xa-hx-x0)/(x1-x0)*bw),int((xa+hx-x0)/(x1-x0)*bw); Y0,Y1=[int(((e+2)/66-y0)/(y1-y0)*bh) for e in (lo,hi)]; X0,X1,Y0,Y1=max(0,X0),min(bw,X1),max(0,Y0),min(bh,Y1); own=(np.abs(bz-d3)<R*2.4+30)&(ba[...,0]>.02); sub=own[Y0:Y1,X0:X1]
    if not sub.any(): print('island',i+1,'not in the picture'); continue
    ys,xs=np.where(sub); Y1=Y0+ys.max()+4; Y0=Y0+max(0,ys.min()-3); X1=X0+xs.max()+4; X0=X0+max(0,xs.min()-3); X1=min(X1,bw); Y1=min(Y1,bh); al=np.where(own,ba[...,0],0)[Y0:Y1,X0:X1]; cc=bcu[Y0:Y1,X0:X1]; cc=np.where((al>.9)[...,None],cc,fill(cc,al>.9)); tiles.append((i,X0,X1,Y0,Y1,al,cc,d3))
AW=2048; tiles.sort(key=lambda t:-(t[4]-t[3])); x=y=rowh=0; pos=[]
sc=min(1.,1900/max(t[2]-t[1] for t in tiles))
sm=[(i,X0,X1,Y0,Y1,zoom(al,sc,order=1) if sc<1 else al,zoom(cc,(sc,sc,1),order=1) if sc<1 else cc,d) for i,X0,X1,Y0,Y1,al,cc,d in tiles]
for t in sm:
    h_,w_=t[5].shape
    if x+w_+8>AW: x=0; y+=rowh+8; rowh=0
    pos.append((x+4,y+4)); x+=w_+8; rowh=max(rowh,h_)
AH=int(np.ceil((y+rowh+8)/4)*4); at=np.zeros((AH,AW,3),np.float32); aa=np.zeros((AH,AW),np.float32); meta['isl']=[]; meta['atlas']=[AW,AH]
for (i,X0,X1,Y0,Y1,al,cc,d),(px,py) in zip(sm,pos): h_,w_=al.shape; at[py:py+h_,px:px+w_]=cc; aa[py:py+h_,px:px+w_]=al; e=lambda v:-2+66*(y0+v/bh*(y1-y0)); meta['isl'].append(dict(i=i,az=[360*(x0+X0/bw*(x1-x0)),360*(x0+X1/bw*(x1-x0))],el=[e(Y0),e(Y1)],uv=[px/AW,(px+w_)/AW,py/AH,(py+h_)/AH],d=float(d)))
out8('isl',fill(at,aa>.5)*(1-(aa>.5))[...,None]+at*(aa>.5)[...,None],aa); print('atlas',AW,AH,'scale',round(sc,3))
# everything together for reflections and for lighting the near island
def smp(I,ex,ax,h,w,Y0=0,Y1=1,X0=0,X1=1):
    v=((np.degrees(ex)+2)/66-Y0)/(Y1-Y0)*h-.5; u=(ax/(2*np.pi)-X0)/(X1-X0)*w-.5; ok=(v>=0)&(v<=h-1)&(u>=-.5)&(u<=w-.5); r=np.zeros(ex.shape+(I.shape[2],),np.float32)
    for c in range(I.shape[2]): r[ok,c]=mc(I[...,c],[v[ok],u[ok]],order=1,mode='nearest')
    return r
f=max(1,W//SW); red=lambda I:I[:I.shape[0]//f*f,:I.shape[1]//f*f].reshape(I.shape[0]//f,f,I.shape[1]//f,f,-1).mean((1,3)) if f>1 else I
V=red(np.dstack([C,a])); f=max(1,W2//SW); Bq=red(np.dstack([bc,ba])); v=smp(V,E,Az,*V.shape[:2]); o=skm*(1-v[...,3:])+v[...,:3]; v=smp(Bq,E,Az,*Bq.shape[:2],y0,y1,x0,x1); o=o*(1-v[...,3:])+v[...,:3]; Image.fromarray((np.sqrt(np.clip(o/ENC,0,1))*255+.5).astype(np.uint8)[::-1]).save(T+'/env.png',compress_level=1); Image.fromarray((tone(o)*255).astype(np.uint8)[::-1]).save(S+'/live/pano.jpg',quality=92)
en=o.reshape(128,SH//128,512,SW//512,3).mean((1,3)); full=np.zeros((256,512,3),np.float32); full[128:]=en*1.15; full[:128]=[.05,.085,.10]; fh=open(S+'/near/env.bin','wb'); fh.write(np.array([512,256],np.int32).tobytes()+full.tobytes()); fh.close()
# waterfalls: hug the cliff from lip to lake
falls=[]
def cliff(azd,w0,w1,sun,lip=None,mist=26,drop=.985):
    xi=int(azd/360*W); cs=[]; hw=max(2,int(W/2048*2)); col=np.median(Z[:,xi-hw:xi+hw+1],1); al=a[:,xi-hw:xi+hw+1,0].mean(1)>.5; first=nr[:,xi]; e=el[:,0]; ok=al&(first if col[np.argmax(e>.03)]<TH else True); top=(np.max(np.where(ok)[0]) if lip is None else np.argmin(abs(np.degrees(e)-lip))); j0=np.argmax(e>.012); hd=col*np.cos(e); yy=8+col*np.sin(e); top=int(top*drop) if lip is None else top; pts=[]; best=1e9
    for j in range(top,j0-1,-1):
        if hd[j]<best: best=hd[j]
        pts.append((yy[j],best))
    pts=np.array(pts); ys=np.linspace(pts[0,0],0,37); o_=np.argsort(pts[:,0]); hh=np.interp(ys,pts[o_,0],pts[o_,1]); hh=np.minimum.accumulate(g(hh,1.2)); hh=hh*(1-.006)-1.5; A_=np.radians(azd); path=[[float(np.sin(A_)*h_),float(y_),float(-np.cos(A_)*h_)] for y_,h_ in zip(ys,hh)]; falls.append(dict(path=path,w0=w0,w1=w1,out=[float(-np.sin(A_)),0,float(np.cos(A_))],mist=mist,sun=sun)); print('fall at',azd,'height',round(ys[0]),'m, distance',round(hh[-1]),'m')
cliff(257.5,9,24,.55,mist=42); cliff(118,7,17,.12,mist=36); cliff(232.5,5,13,.9,mist=24); cliff(196.5,26,60,.8,lip=24,mist=130); cliff(304.5,5,13,.7,mist=22)
for i,sd,w in ((0,-.55,5.),(1,.35,7.),(3,.3,2.4)):
    ia,idst,alt,R=IL[i]; A_=np.radians(ia); vx,vz=np.sin(A_),-np.cos(A_); rx,rz=-vz,vx; q=np.sqrt(1-sd*sd)*.86; tx,tz=vx*idst+rx*R*sd-vx*R*q,vz*idst+rz*R*sd-vz*R*q; n_=np.array([rx*sd-vx*q,rz*sd-vz*q]); y0_=alt-1.; y1_=max(0,alt-(R*3.1 if i else alt)); path=[[float(tx+n_[0]*4*np.sqrt(k)),float(y0_+(y1_-y0_)*k),float(tz+n_[1]*4*np.sqrt(k))] for k in np.linspace(0,1,37)]; falls.append(dict(path=path,w0=w,w1=w*2.4,out=[float(-vx),0,float(-vz)],mist=20 if y1_==0 else 0,nomist=y1_>0,fade=y1_>0,sun=1.,isl=i))
WJ=json.load(open(S+'/near/world.json')); I=WJ['islet']; sx,sz,ex,ez=WJ['spring']; l=np.hypot(ex,ez); t=0
while np.hypot(sx+ex/l*t,sz+ez/l*t)<I['R']*.985: t+=.02
x_,z_=I['x']+sx+ex/l*t,I['z']+sz+ez/l*t; top=I['y']+.035*I['R']*(1-.97)-.36; tm=np.sqrt(np.linspace(0,1,37)*2*top/9.8); falls.append(dict(path=[[float(x_+ex/l*.9*q),float(top-4.9*q*q),float(z_+ez/l*.9*q)] for q in tm],w0=.95,w1=1.9,out=[float(ex/l),0,float(ez/l)],mist=3.4,sun=.8,near=True))
meta['falls']=falls; meta['bands']=[[float(np.sin(np.radians(b))*r),float(h_),float(-np.cos(np.radians(b))*r),float(R_),al,i*.37%1] for i,(b,r,h_,R_,al) in enumerate([(178,900,14,420,.30),(150,620,10,260,.24),(205,1000,18,380,.28),(120,560,9,240,.22),(235,300,7,150,.18),(275,235,6,120,.16),(80,480,9,230,.22),(330,300,7,170,.18),(20,420,8,240,.2)])]
json.dump(meta,open(OUT+'/far.json','w'),separators=(',',':'))
