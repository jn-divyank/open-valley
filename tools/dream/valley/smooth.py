# smooth the scan's steps on cliffs and carve gullies and buttresses into them
import sys; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np
from scipy.ndimage import gaussian_filter as g, map_coordinates as mc
Z=np.load(S+'/geo/Hw.npy'); bad=Z<-1e8; Z[bad]=0; y,x=slice(1400,6000),slice(1500,5800); a=Z[y,x]; rng=np.random.default_rng(11)
def field(s): f=g(rng.standard_normal(a.shape).astype(np.float32),s,mode='wrap'); return f/f.std()
def rid(s): return 1-np.abs(field(s))*1.3
dx=9*field(26)+3.2*field(9)+1.3*field(3.5); dy=9*field(26)+3.2*field(9)+1.3*field(3.5)   # cells of 2 m
sl=g(a,3.); gy,gx=np.gradient(sl,2.); s=np.hypot(gx,gy); m=np.clip((g(s,8)-.35)/.5,0,1); 
rd=np.clip(rid(16),0,1)**5*9+np.clip(rid(40),0,1)**6*16   # gullies: shift the edge into the hill
nx,ny=gx/(s+.05),gy/(s+.05); nx,ny=g(nx,4),g(ny,4)
Y,X=np.mgrid[0:a.shape[0],0:a.shape[1]].astype(np.float32); w=mc(a,[Y+(dy-ny*rd)*m,X+(dx-nx*rd)*m],order=1,mode='nearest'); b=g(w,2.); gy,gx=np.gradient(g(w,1.5),2.); s=np.hypot(gx,gy); q=np.clip((s-.8)/.7,0,1); q=g(q*q*(3-2*q),1.5); Z[y,x]=w*(1-q)+b*q; Z[bad]=-1e9; Z.tofile(S+'/geo/H.raw'); print('carved')
