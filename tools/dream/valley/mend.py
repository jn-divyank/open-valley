# Mends smeared dark patches in a rendered piece's surface colour (shadows baked into the aerial photo). Writes alb.npy next to it. usage: mend.py <scratch> <piece dir> [preview.png]
import sys; S,D=sys.argv[1:3]; sys.path.insert(0,S+'/bl/py')
import numpy as np
from PIL import Image; from scipy.ndimage import gaussian_filter as gf, uniform_filter as uf, binary_opening, binary_dilation
A=np.load(D+'/DiffCol.npy').astype(np.float32)[...,:3]; I=np.load(D+'/Image.npy'); al=I[...,3].astype(np.float32); Z=np.load(D+'/Depth.npy').astype(np.float32)[...,0]; a=np.maximum(al,1e-3)[...,None]; A=np.maximum(A/a,.004); ok=(al>.5)&(Z<1e5)
W=np.array([.3,.6,.1],np.float32); l=A@W; green=(A[...,1]-.5*(A[...,0]+A[...,2]))/np.maximum(l,.004); sst=lambda x,p,q:np.clip((x-p)/(q-p),0,1)**2*(3-2*np.clip((x-p)/(q-p),0,1))
def mg(x,w,s): return gf(x*w,s)/np.maximum(gf(w,s),1e-4)
leaf=sst(green,.16,.34); g0=ok*(1-leaf); m=mg(l,g0+1e-3,3.); dark=ok*(1-leaf)*sst(m,.115,.050)*sst(Z,6500,3500)            # smeared shadow, not trees, not the far snow peaks
var=sum(np.maximum(uf(A[...,c]**2,5)-uf(A[...,c],5)**2,0) for c in range(3)); key=np.abs(A-np.array([.13,.13,.105],np.float32)).max(-1)<.003; flat=binary_dilation(binary_opening((key|(var<2.5e-6))&ok&(Z<9000),iterations=1),iterations=4)&ok      # holes in the scan, filled with one plain colour
light=ok*(1-leaf)*sst(m,.12,.19)*(1-flat); s=40
# fill colour from the sound rock around it, a bit greener, with fine structure borrowed from a sound area
sm=lambda x,w,k:np.repeat(np.repeat(gf(x[::4,::4]*w[::4,::4],k/4)[...],4,0),4,1)[:x.shape[0],:x.shape[1]]
fill=np.zeros_like(A); den=np.zeros_like(l)
for k,wt in ((24,1.),(80,.08),(260,.004)):
    den+=wt*sm(np.ones_like(l),light,k)
    for c in range(3): fill[...,c]+=wt*sm(A[...,c],light,k)
fill/=np.maximum(den,1e-7)[...,None]; fill=np.stack([gf(fill[...,c],5) for c in range(3)],-1); fill=np.where(fill.sum(-1,keepdims=True)<.05,np.array([.20,.19,.17],np.float32),fill)
n=192; best=None; T=light*(Z<4000)
for y in range(0,A.shape[0]-n,48):
    for x in range(0,A.shape[1]-n,48):
        q=T[y:y+n,x:x+n].mean()
        if best is None or q>best[0]: best=(q,y,x)
q,y,x=best; P=l[y:y+n,x:x+n]; P=np.clip(P/gf(P,14),.6,1.5); P=np.block([[P,P[:,::-1]],[P[::-1],P[::-1,::-1]]]); ty,tx=-(-A.shape[0]//(2*n)),-(-A.shape[1]//(2*n)); P=np.tile(P,(ty,tx))[:A.shape[0],:A.shape[1]]
old=np.clip(l/np.maximum(mg(l,g0+1e-3,14.),.004),.55,1.6)          # what fine structure the patch had
f=fill*np.array([.80,.90,.66],np.float32)*.74*(P**1.25)[...,None]*(old**.45)[...,None]; w=np.clip(gf(dark,1.2)*1.15,0,1)*(1-leaf); B=A*(1-w[...,None])+f*w[...,None]; w2=(gf(flat.astype(np.float32),1.3)*(1-leaf))[...,None]; B=B*(1-w2)+fill*np.array([.97,1.,.97],np.float32)*(P**1.2)[...,None]*w2; print('piece',D[-3:],'mended',round(float(dark.mean()),3),'flat',round(float(flat.mean()),4),'sample patch',best)
np.save(D+'/alb.npy',(B*a).astype(np.float16))
if len(sys.argv)>3:
    L=np.minimum(I[...,:3]/a/np.maximum(A,.012),40); f_=lambda c:np.clip(c,0,1)**(1/2.2); H=A.shape[0]; ys=slice(0,int(H*.24)); o=np.concatenate([f_(I[ys][...,:3]*3.5),f_(L[ys]*B[ys]*3.5),f_(B[ys]*1.6)][::-1],0)[::-1]; Image.fromarray((o*255).astype(np.uint8)).save(sys.argv[3])
