# Everything that stands on the walkable island, plus the floating steps and the hovering islet. usage: place.py <scratch> <assets of the first valley>
import sys; S,AS=sys.argv[1:3]; sys.path.insert(0,S+'/bl/py')
import numpy as np, json, gzip
from scipy.ndimage import zoom, map_coordinates as mc
rng=np.random.default_rng(77); I=np.load(S+'/near/isle.npz'); EXT=float(I['EXT']); N=384; px=2*EXT/N
ds=lambda a:a.reshape(N,2,N,2).mean((1,3)); H=ds(I['H']); W={k:ds(I[k]) for k in ('rock','peb','path','dry','grass','d')}
def smp(A,x,z):
    s=np.ndim(x)==0; x,z=np.atleast_1d(np.asarray(x,float)),np.atleast_1d(np.asarray(z,float)); o=mc(A,[(z+EXT)/px-.5,(x+EXT)/px-.5],order=1,mode='nearest'); return float(o[0]) if s else o
gz,gx=np.gradient(H,px); nl=np.sqrt(1+gx**2+gz**2); NX,NY,NZ=-gx/nl,1/nl,-gz/nl
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
# ---- floating steps and islet
ISL=dict(x=38.,y=13.,z=40.,R=7.2,D=9.5); K=np.array([[25.5,3.4,17.5],[29,4.6,18.2],[33,6.,19.6],[37.6,7.6,21.6],[41.6,9.2,24.6],[43.8,10.8,28.6],[43.6,12.2,32.4],[42.2,13.05,35.2]])
def spline(P,n):
    P=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(P)-2):
        t=np.linspace(0,1,40,endpoint=False)[:,None]; a,b,c,d=P[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    o=np.vstack(o+[P[-2][None]]); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(o[:,[0,2]],axis=0),axis=1))]; return np.stack([np.interp(np.linspace(0,L[-1],n),L,o[:,k]) for k in range(3)],1),L[-1]
K[0,1]=smp(H,K[0,0],K[0,2]); ST,SL=spline(K,16); ST=ST[1:-1]; print('stairs length',round(float(SL),1),'steps',len(ST),'rise each',round(float(np.diff(ST[:,1]).mean()),2))
class Vn:  # value noise on a sphere-ish domain
    def __init__(s,seed): s.g=np.random.default_rng(seed).standard_normal((32,32,32)); 
    def __call__(s,p,f): q=(p*f)%32; return mc(s.g,[q[...,0],q[...,1],q[...,2]],order=1,mode='grid-wrap')
def floater(cx,cy,cz,R,D,seed,nt,nr,nb,spring=None):
    n=Vn(seed); th=np.arange(nt)/nt*2*np.pi; P=[];Wt=[]; c=np.stack([np.cos(th),np.zeros(nt),np.sin(th)],1); rim=R*(1+.13*n(c+5,1.3)+.06*n(c+9,3.1)+.03*n(c,7.))
    for i in range(nr+1):
        s=i/nr; r=rim*s; y=.035*R*(1-s*s)-.10*min(R,2.5)*max(0,s-.82)**2*30*.55; p=np.stack([c[:,0]*r,np.full(nt,y),c[:,2]*r],1); p[:,1]+=.03*np.sqrt(R)*n(p/R*2+3,1.7)*(1-ss(.0,.3,.3-s)*0)
        if spring is not None:
            d=np.hypot(p[:,0]-spring[0],p[:,2]-spring[1]); p[:,1]-=.42*ss(1.5,.7,d); e=np.array(spring[2:]); t=np.clip(((p[:,0]-spring[0])*e[0]+(p[:,2]-spring[1])*e[1])/(e@e),0,1.3); d2=np.hypot(p[:,0]-spring[0]-t*e[0],p[:,2]-spring[1]-t*e[1]); p[:,1]-=.30*ss(.85,.35,d2)*(d>.9)
        P.append(p); Wt.append(np.stack([ss(.86,1.,np.full(nt,s))*.9,np.zeros(nt),np.zeros(nt),np.zeros(nt)],1))
    # underside: a rounded lip, a shallow belly, and a few hanging spires of different length
    rs=np.random.default_rng(seed*31+7); K_=max(3,int(3+R*.9)); sp=[]; 
    for q in range(K_): aa=rs.random()*6.28; rr=(0 if q==0 else (.22+.50*rs.random()))*R; sp.append((np.cos(aa)*rr,np.sin(aa)*rr,(1. if q==0 else .30+.5*rs.random())*D,(.25 if q==0 else .11+.10*rs.random())*R*1.15))
    for i in range(1,nb+1):
        t=i/nb; s=(1-t)**.72 if t<1 else 0.; bul=1+.035*np.sin(min(1,t*5)*np.pi); r=rim*s*bul; x,zz=c[:,0]*r,c[:,2]*r; wx=x+.10*R*n(np.stack([x,zz,x*0+seed],1)/R*2.1,1.); wz=zz+.10*R*n(np.stack([x,zz,x*0+seed+9],1)/R*2.1,1.); y=.22*D*(1-s**5)**.6*(1+.30*n(np.stack([x,zz,x*0],1)/R*1.6+seed,1.))
        for sx_,sz_,h_,w_ in sp: dd=np.hypot(wx-sx_,wz-sz_)/w_; y=y+h_*.80*np.exp(-dd**1.35)*(1-s**6)
        y=y+.035*D*n(np.stack([x,y*.6,zz],1)/R*4+seed,1.)*(1-s**8); st_=D/9; f_=y/st_-np.floor(y/st_); y=y*.65+.35*(np.floor(y/st_)+ss(.2,.7,f_))*st_; P.append(np.stack([x,-np.maximum(y,0)-.015*R-.05*min(1,t*8),zz],1)); Wt.append(np.tile([1.,0,0,0],(nt,1)))
    P=np.concatenate(P); Wt=np.concatenate(Wt); m=nr+nb+1; a=np.arange(m-1)[:,None]*nt+np.arange(nt); b=np.arange(m-1)[:,None]*nt+(np.arange(nt)+1)%nt; T=np.concatenate([np.stack([a,b,a+nt],-1).reshape(-1,3),np.stack([b,b+nt,a+nt],-1).reshape(-1,3)]); 
    f=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); 
    if f[-1-nt*nb][1]<0 and False: pass
    nn=np.zeros_like(P); [np.add.at(nn,T[:,k],f) for k in range(3)]; nn/=np.linalg.norm(nn,axis=1)[:,None]+1e-9
    if nn[nt*(nr//2)][1]<0: nn=-nn; T=T[:,::-1]
    nn[:nt]=[0,1,0]; ny=nn[:,1]; Wt[:,0]=np.maximum(Wt[:,0],ss(.75,.45,ny)); return P+[cx,cy,cz],nn,Wt,T
FP,FN,FW,FT=[],[],[],[]; base=0; rngs=[]
def addf(a):
    global base
    P,n,w,T=a; FP.append(P);FN.append(n);FW.append(w);FT.append(T+base); rngs.append([len(np.concatenate(FT[:-1])) if len(FT)>1 else 0,len(T)]); base+=len(P)
e=np.array([-.94,-.34]); spring=[-.8,-.6,*(e*7.4)]; addf(floater(ISL['x'],ISL['y'],ISL['z'],ISL['R'],ISL['D'],3,128,22,34,spring)); 
sizes=[]
for i,p in enumerate(ST): R=.84+.14*rng.random(); sizes.append(R); addf(floater(p[0],p[1]-.03,p[2],R,1.1+1.0*rng.random(),40+i,30,5,14))
for i in range(9):  # loose crumbs of rock drifting under the islet and the steps
    a=rng.random()*6.28; q=ST[rng.integers(2,len(ST))] if i>3 else np.array([ISL['x'],ISL['y']-4,ISL['z']]); r=2.6 if i>3 else 8.5; addf(floater(q[0]+np.cos(a)*r,q[1]-1-2.5*rng.random(),q[2]+np.sin(a)*r,.3+.35*rng.random(),.6+.5*rng.random(),70+i,12,2,5))
FP,FN,FW,FT=map(np.concatenate,(FP,FN,FW,FT)); print('floaters',len(FP),'verts',len(FT),'tris')
top0=FP[:128*23]; 
def isletY(x,z): i=np.argmin((top0[:,0]-x)**2+(top0[:,2]-z)**2); return float(top0[i,1])
# ---- trees: kind, x, z, scale, turn, tint
T=[('oak',-9,-18,1.0,.3,.4),('oak',25,-13,.82,2.,.6),('cherry',13.5,-7.5,1.05,.5,.5),('cherry',-17.5,3.5,.95,2.4,.4),('cherry',-12,-8,.8,4,.6),('oak',-27,-6,.72,1.2,.5)]
for _ in range(400):
    if sum(t[0][:3]=='fir' for t in T)>=15: break
    x,z=rng.uniform(-36,38),rng.uniform(-34,-6); 
    if smp(W['d'],x,z)<3.2 or smp(W['path'],x,z)>.05 or min(np.hypot(x-t[1],z-t[2])/(1.6 if t[0][:3]=='fir' else 2.7) for t in T)<2.3 or (abs(x+1)<9 and z>-14): continue
    T.append(('fira' if rng.random()<.6 else 'firb',x,z,.45+.42*rng.random(),rng.random()*6.28,rng.random()))
trees=[dict(k=k,x=float(x),y=float(smp(H,x,z))-(.12*s if k[:3]=='fir' else .06),z=float(z),s=float(s),rot=float(r),tint=float(t)) for k,x,z,s,r,t in T]
trees.append(dict(k='cherry',x=ISL['x']+2.1,y=isletY(ISL['x']+2.1,ISL['z']+2.4)-.1,z=ISL['z']+2.4,s=.92,rot=1.1,tint=.5,isl=1))
bush=[]; 
for _ in range(900):
    if len(bush)>=30: break
    x,z=rng.uniform(-44,46,2); d=smp(W['d'],x,z); 
    if d<1.6 or smp(W['path'],x,z)>.02 or smp(W['peb'],x,z)>.1 or np.hypot(x+1,z-6)<6 or (z>8 and rng.random()<.62) or (d>9 and rng.random()<.6): continue
    bush.append(dict(k='bush',x=float(x),y=float(smp(H,x,z))-.12,z=float(z),s=float(.55+.8*rng.random()),rot=float(rng.random()*6.28),tint=float(rng.random())))
for a,s in ((.6,.6),(2.6,.5),(5.4,.55)): x=ISL['x']+np.cos(a)*5.6; z=ISL['z']+np.sin(a)*5.6; bush.append(dict(k='bush',x=x,y=isletY(x,z)-.1,z=z,s=s,rot=a,tint=.5,isl=1))
# ---- rocks
R=json.load(open(S+'/near/rocks.json')); by={}
for i,r in enumerate(R):
  for r in (r,r['low']): r['pos']=np.array(r['pos']).reshape(-1,3); r['nor']=np.array(r['nor']).reshape(-1,3); r['uv']=np.array(r['uv']).reshape(-1,2); r['idx']=np.array(r['idx']).reshape(-1,3)
  by.setdefault(R[i]['set'],[]).append(i)
big=by['rock_moss_set_01']+by['boulder_01']*2+by['namaqualand_boulder_04']*2+by['namaqualand_boulder_02']; mid=by['rock_moss_set_02']+by['boulder_01']; small=by['namaqualand_rocks_01']+by['stone_01']; peb=by['namaqualand_stones_01']+by['stone_01']+by['namaqualand_rocks_01'][:2]
inst=[]; col=[]
def quat(yaw,n,tilt): # turn about y, then lean to the ground normal
    a=np.array([0,np.sin(yaw/2),0,np.cos(yaw/2)]); n=np.array(n,float)*[tilt,1,tilt]; n/=np.linalg.norm(n); b=np.array([n[2],0,-n[0],1+n[1]]); b/=np.linalg.norm(b); x1,y1,z1,w1=b; x2,y2,z2,w2=a; return np.array([w1*x2+x1*w2+y1*z2-z1*y2,w1*y2-x1*z2+y1*w2+z1*x2,w1*z2+x1*y2-y1*x2+z1*w2,w1*w2-x1*x2-y1*y2-z1*z2])
def put(i,x,z,size,sink=.25,tilt=.7,moss=0.,y=None,nrm=None):
    r=R[i]; s=size/max(r['size'][0],r['size'][2]); nrm=nrm if nrm is not None else [smp(NX,x,z),smp(NY,x,z),smp(NZ,x,z)]; y=float(smp(H,x,z)) if y is None else y; inst.append((i,np.array([x,y-sink*r['size'][1]*s,z]),quat(rng.random()*6.28,nrm,tilt),s,moss)); h=r['size'][1]*s*(1-sink)
    if h>.42: col.append([round(float(x),2),round(float(z),2),round(float((r['size'][0]+r['size'][2])*s*.23),2),round(float(y+h),2)])
P=[]
def far_enough(x,z,r): 
    if any((x-a)**2+(z-b)**2<((r+c)*.42)**2 for a,b,c in P): return False
    P.append((x,z,r)); return True
hero=[(14.5,34.5,3.6),(5.2,35.5,3.1),(15.8,28.5,2.7),(3.4,30.2,2.2),(17.6,31.6,2.2),(8.2,40.2,3.4),(12.8,39.6,2.6),(-24.5,9.5,2.6),(-27,12.5,1.7),(23.2,20.8,2.3),(28.6,15.4,2.5),(24.6,14.2,1.5),(-7.2,14.8,1.9),(-5.6,16.4,1.1),(8.6,-3.2,2.0),(9.8,-1.9,1.1)]
for x,z,s in hero:
    if smp(H,x,z)>-1: P.append((x,z,s)); put(big[rng.integers(len(big))],x,z,s,.22,.6,.5)
def scatter(n,pool,s0,s1,test,sink=.25,moss=.4,pw=1.6,tries=60):
    k=0
    for _ in range(n*tries):
        if k>=n: break
        x,z=rng.uniform(-52,54),rng.uniform(-50,52); 
        if not test(x,z): continue
        s=s0+(s1-s0)*rng.random()**pw
        if not far_enough(x,z,s): continue
        put(pool[rng.integers(len(pool))],x,z,s,sink,.8,moss); k+=1
    return k
d=lambda x,z:smp(W['d'],x,z); rockA=lambda x,z:smp(W['rock'],x,z); pth=lambda x,z:smp(W['path'],x,z); bch=lambda x,z:np.exp(-(((x+21)/15)**2+((z-23)/10)**2))
a1=scatter(78,big,1.4,3.6,lambda x,z:-3.5<d(x,z)<2.2 and bch(x,z)<.35 and pth(x,z)<.02,.3,.35)
a2=scatter(120,mid,.5,1.5,lambda x,z:-3<d(x,z)<4 and bch(x,z)<.6 and pth(x,z)<.02,.28,.35)
a3=scatter(26,mid+big[:6],.5,1.7,lambda x,z:d(x,z)>5 and pth(x,z)<.02 and np.hypot(x+1,z-6)>4.5,.38,.6)
a4=scatter(60,mid,.25,.8,lambda x,z:bch(x,z)>.3 and -4<d(x,z)<4 ,.35,.1,2.2)
P=[]
near_edge=lambda x,z:-.75<smp(H,x,z)<1.15 and pth(x,z)<.6
a5=scatter(1150,peb,.10,.42,lambda x,z:near_edge(x,z) and bch(x,z)>.18,.3,0,2.4)
a6=scatter(420,small,.18,.6,lambda x,z:near_edge(x,z) and bch(x,z)<=.3,.3,.2,2)
a7=scatter(150,small,.10,.34,lambda x,z:d(x,z)>3 and .02<pth(x,z)<.7,.45,.1,1.5)
for k in range(9): # islet stones around the spring and the rim
    a=k*.7+.4; r=(1.75 if k<5 else 5.4)+.3*rng.random(); x=ISL['x']+(-.8 if k<5 else 0)+np.cos(a)*r; z=ISL['z']+(-.6 if k<5 else 0)+np.sin(a)*r
    if (x-ISL['x']-spring[0])*e[0]+(z-ISL['z']-spring[1])*e[1]>1.2 and abs((x-ISL['x']-spring[0])*e[1]-(z-ISL['z']-spring[1])*e[0])<.8: continue
    put(mid[rng.integers(len(mid))],x,z,.5+.7*rng.random(),.35,0,.5,isletY(x,z),[0,1,0])
print('rocks',a1,a2,a3,a4,'stones',a5,a6,a7)
def rot(q,v): u=q[:3]; return v+2*np.cross(u,np.cross(u,v)+q[3]*v)
RP,RN,RU,RQ,RF,RT=[],[],[],[],[],[]; b=0; nt=0; key=lambda p:(int((p[0]+60)//20),int((p[2]+60)//20)); groups={}
for q in inst: groups.setdefault(key(q[1]),[]).append(q)
chunks=[]
for kk,g in sorted(groups.items()):
    c=[]; pts=[]
    for lod in (0,1):
        a=nt
        for i,p,q,s,m in g:
            wide=s*max(R[i]['size'][0],R[i]['size'][2]); r=R[i] if (lod==0 and not (wide<.28 or (.5<=wide<.85 and R[i]['set'][:9]=='rock_moss'))) else R[i]['low']
            if lod and wide<.16: continue
            n=len(r['pos']); RP.append(rot(q,r['pos']*s)+p); RN.append(rot(q,r['nor'])); RU.append(r['uv']); RQ.append(np.tile(q,(n,1))); RF.append(np.tile([R[i]['layer'],m*255,(p[0]*37.7+p[2]*91.3)%1*255,0],(n,1))); RT.append(r['idx']+b); b+=n; nt+=len(r['idx']); pts.append(RP[-1])
        c+=[a,nt-a]
    pts=np.concatenate(pts); lo,hi=pts.min(0),pts.max(0); chunks.append(c+[round(float(v),2) for v in (lo+hi)/2]+[round(float(np.linalg.norm(hi-lo)/2),2)])
RP,RN,RU,RQ,RF,RT=map(np.concatenate,(RP,RN,RU,RQ,RF,RT)); print('near tris',sum(c[1] for c in chunks),'far tris',sum(c[3] for c in chunks)); RTb=np.concatenate([RT[c[0]:c[0]+c[1]] for c in chunks])
print('rock mesh',len(RP),'verts',len(RT),'tris',len(chunks),'chunks')
# ---- soup for the light baker
V=[];F=[];A=[];b=0
def add(P,T,alb,op=255):
    global b
    V.append(P.astype(np.float32)); F.append((T+b).astype(np.uint32)); A.append(np.tile(np.array([*alb,op],np.uint8),(len(T),1)) if np.ndim(op)==0 else np.c_[np.tile(np.array(alb,np.uint8),(len(T),1)),op]); b+=len(P)
xs=(np.arange(N)+.5)*px-EXT; gX,gZ=np.meshgrid(xs,xs); q=np.arange(N*N).reshape(N,N); land=(H>-2.6); cl=land[:-1,:-1]&land[1:,:-1]&land[:-1,1:]&land[1:,1:]; a,c,d_,e_=q[:-1,:-1][cl],q[1:,:-1][cl],q[:-1,1:][cl],q[1:,1:][cl]; TT=np.concatenate([np.stack([a,c,d_],1),np.stack([d_,c,e_],1)]); add(np.stack([gX,H,gZ],-1).reshape(-1,3),TT,(62,74,34))
add(np.array([[-3e3,-.02,-3e3],[3e3,-.02,-3e3],[3e3,-.02,3e3],[-3e3,-.02,3e3]]),np.array([[0,2,1],[0,3,2]]),(18,34,38)); add(RP,RTb,(96,94,86)); add(FP,FT,(84,86,66))
leaf={'oak':(48,66,22),'cherry':(176,112,128),'fira':(22,34,16),'firb':(22,34,16),'bush':(44,62,22)}; G={}
for k in leaf:
    r=gzip.open(f'{AS}/t_{k}.bin').read(); n,ni=np.frombuffer(r,np.uint32,2); o=8; p=np.frombuffer(r,np.float32,n*3,o).reshape(-1,3); o+=n*12+n*8; nn=np.frombuffer(r,np.int8,n*4,o).reshape(-1,4)[:,:3]/127; o+=n*4; ad=np.frombuffer(r,np.uint8,n*4,o).reshape(-1,4); o+=n*4; t=np.frombuffer(r,np.uint32,ni,o).reshape(-1,3); G[k]=(p,t,ad[t[:,0],2],nn,np.frombuffer(r,np.float32,n*2,8+n*12).reshape(-1,2),ad)
for k in ('cherry','fira','firb'): q_=np.load(S+f'/near/{k}.npz'); G[k]=(q_['p'],q_['t'],q_['ad'][q_['t'][:,0],2],q_['n'],q_['uv'],q_['ad'])
TP_,TN,TU,TD,TT_,TC=[],[],[],[],[],[]; tb=0; crown=[dict(t,rot=t['rot']+2.1,s=t['s']*.95,leaf=1,y=t['y']+.25*t['s']) for t in trees if t['k']=='oak']
for t in trees+crown+bush:
    p,tt,kd,nn,uv,ad=G[t['k']]; c,s=np.cos(t['rot']),np.sin(t['rot']); Q=np.stack([c*p[:,0]+s*p[:,2],p[:,1],-s*p[:,0]+c*p[:,2]],1)*t['s']+[t['x'],t['y'],t['z']]
    if t.get('leaf'): tt=tt[kd>0]; kd=kd[kd>0]
    op={'cherry':105,'oak':92}.get(t['k'],118); add(Q,tt,leaf[t['k']],np.where(kd>0,op,255).astype(np.uint8)); used=np.unique(tt); mp=np.zeros(len(p),np.int64); mp[used]=np.arange(len(used)); Nn=np.stack([c*nn[:,0]+s*nn[:,2],nn[:,1],-s*nn[:,0]+c*nn[:,2]],1); TP_.append(Q[used]); TN.append(Nn[used]); TU.append(uv[used]); kk={'fira':0,'firb':0,'oak':1,'cherry':2,'bush':3}[t['k']]; a4=ad[used].copy(); a4[:,3]=kk; TD.append(a4); TC.append(np.full(len(used),t['tint']*255)); TT_.append(mp[tt]+tb); tb+=len(used)
TP_,TN,TU,TD,TT_,TC=map(np.concatenate,(TP_,TN,TU,TD,TT_,TC)); lf=TD[:,2:3]>0; np.c_[TP_+TN*np.where(lf,.10,.03),TN].astype(np.float32).tofile(S+'/near/q_trees.bin'); print('trees',len(TP_),'verts',len(TT_),'tris')
V,F,A=map(np.concatenate,(V,F,A)); f=open(S+'/near/soup.bin','wb'); f.write(np.array([len(V),len(F)],np.uint32).tobytes()+V.tobytes()+F.tobytes()+A.tobytes()); f.close(); print('soup',len(V),len(F))
# ---- points to light: ground texture, rocks, floaters
LN=1536; LE=48.; lx=(np.arange(LN)+.5)/LN*2*LE-LE; LX,LZ=np.meshgrid(lx,lx); fu,fv=np.clip((LX+EXT)/px-.5,0,N-1.001),np.clip((LZ+EXT)/px-.5,0,N-1.001); iu,iv=fu.astype(int),fv.astype(int); fu-=iu; fv-=iv; ha,hd,hc,he=H[iv,iu],H[iv,iu+1],H[iv+1,iu],H[iv+1,iu+1]; LH=np.where(fu+fv<1,ha+fu*(hd-ha)+fv*(hc-ha),he+(1-fu)*(hc-he)+(1-fv)*(hd-he)) # exactly the drawn triangles
m=LH>-1.9; Q=np.stack([LX[m],np.maximum(LH[m]+.03,.04),LZ[m],smp(NX,LX[m],LZ[m]),smp(NY,LX[m],LZ[m]),smp(NZ,LX[m],LZ[m])],1).astype(np.float32); Q.tofile(S+'/near/q_ground.bin'); np.save(S+'/near/q_mask.npy',m)
RQP=RP+RN*.012; RQP[:,1]=np.maximum(RQP[:,1],.04); np.c_[RQP,RN].astype(np.float32).tofile(S+'/near/q_rocks.bin'); np.c_[FP+FN*.02,FN].astype(np.float32).tofile(S+'/near/q_float.bin'); print('ground points',len(Q))
np.savez_compressed(S+'/near/geo.npz',H=H.astype(np.float32),N=np.stack([NX,NY,NZ],-1).astype(np.float32),cl=cl,RP=RP,RN=RN,RU=RU,RQ=RQ,RF=RF,RT=RT,FP=FP,FN=FN,FW=FW,FT=FT,TP=TP_,TN=TN,TU=TU,TD=TD,TT=TT_,TC=TC,**{'w_'+k:v for k,v in W.items()})
json.dump(dict(ext=EXT,n=N,lightExt=LE,trees=trees,bush=bush,rocks=col,steps=[[round(float(v),3) for v in p]+[round(s,2)] for p,s in zip(ST,sizes)],stairStart=[float(v) for v in K[0]],stairEnd=[float(v) for v in K[-1]],islet=ISL,spring=spring,rockChunks=chunks,floatRanges=rngs),open(S+'/near/world.json','w'))
