# clean and grade a render: smooth the light (not the texture), add air, tone map. post.py S dir out.jpg exposure
import sys; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np, os
from PIL import Image
D=sys.argv[2]; ex=float(sys.argv[4]); I=np.load(D+'/Image.npy'); Z=np.load(D+'/Depth.npy')[...,0].copy(); N=np.load(D+'/Normal.npy'); A=np.load(D+'/DiffCol.npy'); al=I[...,3]; a=np.maximum(al,1e-3)[...,None]; ok=al>.02; Z[~ok]=1e5; Z=np.minimum(Z,1e5)
alb=np.maximum(A/a,.012); L=np.where(ok[...,None],I[...,:3]/a/alb,0); L=np.minimum(L,40); lz=np.log(Z+1)
def atrous(L,s,kz,kn,kl):
    p=2*s+1; pad=lambda q,v=None:np.pad(q,((p,p),(p,p))+((0,0),)*(q.ndim-2),**({'mode':'edge'} if v is None else {'constant_values':v})); H,W=L.shape[:2]; L=pad(L); lz=pad(globals()['lz']); N=pad(globals()['N']); ok=pad(globals()['ok'],False)
    k=[1/16,1/4,3/8,1/4,1/16]; o=np.zeros_like(L); w=np.zeros(L.shape[:2],np.float32); lum=L.mean(2)
    for i in range(5):
        for j in range(5):
            dy,dx=(i-2)*s,(j-2)*s; R=lambda q:np.roll(q,(dy,dx),(0,1)); ww=k[i]*k[j]*np.exp(-np.abs(R(lz)-lz)*kz/s)*(.12+.88*np.clip((R(N)*N).sum(2),0,1)**kn)*np.exp(-np.abs(np.sqrt(R(lum))-np.sqrt(lum))*kl)*R(ok); o+=R(L)*ww[...,None]; w+=ww
    return (o/np.maximum(w,1e-6)[...,None])[p:p+H,p:p+W]
for s,kl in ((1,2.5),(2,4.),(4,7.)): L=atrous(L.astype(np.float32),s,60,14,kl)
c=L*(np.maximum(np.load(D+'/alb.npy').astype(np.float32)/a,.012) if os.path.exists(D+'/alb.npy') else alb); np.save(D+'/clean.npy',np.dstack([c*al[...,None],al]).astype(np.float32))
def tone(c): return np.clip((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0,1)
if out:=sys.argv[3]:
    fo=(1-np.exp(-np.maximum(Z-150,0)/13000))[...,None]; F=np.array([.52,.47,.60]); c=c*(1-fo*.9)+F*fo; bg=np.array([.36,.45,.68]); c=c*a+bg*(1-a); Image.fromarray((tone(c*ex)**(1/2.2)*255).astype(np.uint8)[::-1]).save(out,quality=92)
print('ok',c.shape)
