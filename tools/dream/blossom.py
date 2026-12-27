# Draws blossom twigs flower by flower and re-dresses the cherry tree with them. usage: blossom.py <scratch> <first valley assets>
import sys; S,AS=sys.argv[1:3]; sys.path.insert(0,S+'/bl/py')
import numpy as np, gzip
from PIL import Image
rng=np.random.default_rng(9); C=1024; at=np.zeros((2*C,2*C,4),np.float32)
def over(I,x0,y0,col,al):
    h,w=al.shape; X0,Y0=max(0,x0),max(0,y0); X1,Y1=min(I.shape[1],x0+w),min(I.shape[0],y0+h)
    if X1<=X0 or Y1<=Y0: return
    a=al[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; c=col[Y0-y0:Y1-y0,X0-x0:X1-x0]; D=I[Y0:Y1,X0:X1]; D[...,:3]=D[...,:3]*(1-a)+c*a; D[...,3:]=D[...,3:]*(1-a)+a
def flower(I,x,y,r,sh,tilt,rot,hue):
    n=int(r*1.25); yy,xx=np.mgrid[-n:n+1,-n:n+1].astype(np.float32); ca,sa=np.cos(rot),np.sin(rot); u=(xx*ca+yy*sa)/r; v=(-xx*sa+yy*ca)/r/tilt; R=np.hypot(u,v); A=np.arctan2(v,u); al=np.zeros_like(R); col=np.zeros(R.shape+(3,),np.float32); tip=np.array([1.,.93,.95])*(1-hue)+np.array([.99,.80,.87])*hue; base=np.array([.93,.50,.64])
    for k in rng.permutation(5):
        a=(A-k*1.2566+np.pi)%(2*np.pi)-np.pi; pr=.98*(1-.05*rng.random()); w=.70*np.sqrt(np.clip(np.sin(np.clip(R/pr,0,1)*np.pi*.80+.18),0,1)); notch=1-.10*np.exp(-(a/.10)**2); m=np.clip((w-np.abs(a))*R*r/1.6+.5,0,1)*np.clip((pr*notch-R)*r/1.6+.5,0,1); q=np.clip(R/pr,0,1)[...,None]; vein=1-.045*np.cos(a*42)[...,None]*q; ed=np.clip(np.abs(a)/np.maximum(w,.05),0,1)[...,None]; c=(base*(1-q**.55)+tip*q**.55)*vein*(1-.13*ed**3)*(.93+.10*rng.random()); col=col*(1-m[...,None])+c*m[...,None]; al=al+m*(1-al)
    st=np.clip((.13-R)*r/1.5+.5,0,1); col=col*(1-st[...,None])+np.array([.72,.28,.36])*st[...,None]
    for k in range(9): a=rng.random()*6.28; d=.20+.20*rng.random(); m=np.clip((.045-np.hypot(u-np.cos(a)*d,v-np.sin(a)*d))*r+.5,0,1); col=col*(1-m[...,None])+np.array([.98,.80,.42])*m[...,None]
    over(I,int(x)-n,int(y)-n,col*sh,al)
def stick(I,p,q,w0,w1,c):
    p,q=np.array(p,float),np.array(q,float); L=np.hypot(*(q-p)); 
    for t in np.linspace(0,1,int(L/3)+2): x,y=p+(q-p)*t; r=w0+(w1-w0)*t; n=int(r)+2; yy,xx=np.mgrid[-n:n+1,-n:n+1]; m=np.clip(r-np.hypot(xx,yy)+.5,0,1); over(I,int(x)-n,int(y)-n,np.broadcast_to(np.array(c)*(.8+.3*rng.random()),m.shape+(3,)),m)
for k in range(4):
    I=np.zeros((C,C,4),np.float32); br=[.23,.15,.13]; P=[(C/2+rng.normal(0,8),C-6)]; a=-np.pi/2+rng.normal(0,.12); pts=[]
    for s in range(9): P.append((P[-1][0]+np.cos(a)*96,P[-1][1]+np.sin(a)*96)); a+=rng.normal(0,.20)-.10*(a+np.pi/2)
    for i,(p,q) in enumerate(zip(P[:-1],P[1:])):
        stick(I,p,q,9-i*.8,8.2-i*.8,br); pts+=[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for t in rng.random(4+i//2)]
        if i in(1,2,3,4,5,6,7):
            for sd in ((-1,1) if rng.random()<.75 else (rng.choice([-1,1]),)):
                b=-np.pi/2+sd*(.65+.45*rng.random()); L=(330-28*i)*(.7+.45*rng.random()); e=(q[0]+np.cos(b)*L,q[1]+np.sin(b)*L); m=(q[0]+np.cos(b)*L*.5+rng.normal(0,14),q[1]+np.sin(b)*L*.5+10); stick(I,q,m,4.6,3.4,br); stick(I,m,e,3.4,2,br); pts+=[(m[0]+(e[0]-m[0])*t,m[1]+(e[1]-m[1])*t) for t in rng.random(int(L/22))]+[(q[0]+(m[0]-q[0])*t,q[1]+(m[1]-q[1])*t) for t in rng.random(int(L/38))]
    pts=np.array(pts); pts+=rng.normal(0,20,pts.shape); pts=pts[(pts[:,0]>62)&(pts[:,0]<C-62)&(pts[:,1]>62)&(pts[:,1]<C-40)]; o=rng.permutation(len(pts))
    for i,j in enumerate(o):
        x,y=pts[j]; z=i/len(o)
        if rng.random()<.05: flower(I,x,y,20,.80,.5,rng.random()*6.28,1.); continue
        flower(I,x,y,(40+18*rng.random()),.60+.42*z,.55+.45*rng.random(),rng.random()*6.28,rng.random()**1.5)
    m=I[...,3:]; I[...,:3]=np.where(m>0,I[...,:3]/np.maximum(m,1e-3),0); at[(k//2)*C:(k//2+1)*C,(k%2)*C:(k%2+1)*C]=I
a=at[...,3:]; from scipy.ndimage import gaussian_filter as g
b=np.dstack([g(at[...,c]*a[...,0],9) for c in range(3)])/np.maximum(g(a[...,0],9),1e-3)[...,None]; b=np.where(g(a[...,0],9)[...,None]>.004,b,[.93,.75,.82]); at[...,:3]=np.where(a>.6,at[...,:3],b); im=Image.fromarray((np.clip(at,0,1)*255).astype(np.uint8),'RGBA').resize((1024,1024),Image.LANCZOS); im.save(S+'/near/lay/blossom.png'); bg=Image.new('RGB',(1024,1024),(70,90,120)); bg.paste(im,mask=im.split()[3]); bg.save(S+'/live/blossom.jpg'); print('cover',(np.asarray(im)[...,3]>128).mean())
# ---- tree: keep the old wood, replace each big card by several small twigs
r=gzip.open(f'{AS}/t_cherry.bin').read(); n,ni=np.frombuffer(r,np.uint32,2); o=8; p=np.frombuffer(r,np.float32,n*3,o).reshape(-1,3); uv=np.frombuffer(r,np.float32,n*2,o+n*12).reshape(-1,2); nn=np.frombuffer(r,np.int8,n*4,o+n*20).reshape(-1,4)[:,:3]/127; ad=np.frombuffer(r,np.uint8,n*4,o+n*24).reshape(-1,4); t=np.frombuffer(r,np.uint32,ni,o+n*28).reshape(-1,3); wood=t[ad[t[:,0],2]==0]; nw=int((ad[:,2]==0).sum()); assert wood.max()<nw
L=p[nw:].reshape(-1,5,3); cen=L[:,0]; mid=np.array([cen[:,0].mean(),np.percentile(cen[:,1],38),cen[:,2].mean()]); V,Uv,Nn,Ad,T=[],[],[],[],[]; b0=nw
wp=p[wood].mean(1); wa=np.linalg.norm(np.cross(p[wood[:,1]]-p[wood[:,0]],p[wood[:,2]]-p[wood[:,0]]),axis=1); hi=(wp[:,1]>2.6)*wa; ends=wp[rng.choice(len(wp),190,p=hi/hi.sum())]+rng.normal(0,.12,(190,3)) # also along the bare limbs
for c in np.vstack([cen,ends]):
    out=c-mid; ol=np.linalg.norm(out); out/=ol+1e-6
    for _ in range(4):
        q=c+rng.normal(0,.27,3); d=out*.9+rng.normal(0,.55,3)+[0,.12,0]; d/=np.linalg.norm(d); f=rng.normal(0,1,3); f-=f@d*d; f/=np.linalg.norm(f); s=np.cross(d,f); h=.30+.17*rng.random(); w=h*(1 if rng.random()<.5 else -1); k=rng.integers(4); u0,v0=(k%2)*.5,(k//2)*.5; base=q-d*h; tip=q+d*h; dr=np.array([0,-.10*h,0]); cn=out*.75+f*np.sign(f@out)*.45+[0,.25,0]; cn/=np.linalg.norm(cn)
        for x,y in ((-1,0),(1,0),(1,1),(-1,1)): V.append((base if y==0 else tip+dr)+s*w*x); Uv.append((u0+.002+.496*(x*.5+.5),v0+.002+.496*(1-y))); Nn.append(cn); Ad.append((255,int(min(255,40+ol*42+60*y)),1,0))
        T+=[(b0,b0+1,b0+2),(b0,b0+2,b0+3)]; b0+=4
np.savez(S+'/near/cherry.npz',p=np.vstack([p[:nw],V]).astype(np.float32),uv=np.vstack([uv[:nw],Uv]).astype(np.float32),n=np.vstack([nn[:nw],Nn]).astype(np.float32),ad=np.vstack([ad[:nw],Ad]).astype(np.uint8),t=np.vstack([wood,T]).astype(np.int64)); print('cherry',len(V)+nw,'verts',len(T)+len(wood),'tris')
