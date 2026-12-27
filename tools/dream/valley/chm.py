# Finds every tree in the valley from the surface scan (surface minus ground).
import sys,re,glob; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np, tifffile
from scipy import ndimage as nd
G=S+'/geo/'; H=np.load(G+'H2.npy',mmap_mode='r'); C=np.load(G+'C2.npy',mmap_mode='r'); E0,N1=np.load(G+'org.npy'); out=[]
def one(f):
    e,n=map(int,re.findall(r'_(\d+)_(\d+)',f)[0]); d=tifffile.imread(f).astype(np.float32); d=np.maximum(np.maximum(d[::2,::2],d[1::2,::2]),np.maximum(d[::2,1::2],d[1::2,1::2]))  # 1 m, highest point
    y=int((N1-(n+1)*1000)/2); x=int((e*1000-E0)/2); h=np.array(H[y:y+500,x:x+500]); g=nd.zoom(np.pad(h,((0,1),(0,1)),'edge'),(1001/501,1001/501),order=1)[:1000,:1000]
    c=np.array(C[y:y+500,x:x+500]).astype(float).repeat(2,0).repeat(2,1); chm=d-g; gy,gx=np.gradient(nd.gaussian_filter(g,2)); sl=np.hypot(gx,gy)
    s=nd.gaussian_filter(chm,.8); mx=nd.maximum_filter(s,5)==s; green=(c[...,1]>=c[...,0]*.96)&(c[...,1]>c[...,2]*.95)&(c.sum(2)<430)
    m=mx&(chm>4)&(chm<48)&green&(sl<1.8); r,k=np.where(m); br=c[r,k]; t=np.c_[e*1000+k+.5,(n+1)*1000-r-.5,chm[r,k],br]; return t
from concurrent.futures import ThreadPoolExecutor as T
with T(2) as ex: out=list(ex.map(one,sorted(glob.glob(G+'dsm_*.tif'))))
t=np.concatenate(out); np.save(G+'trees.npy',t.astype(np.float64)); print(len(t),'trees, height percentiles',np.percentile(t[:,2],[5,25,50,75,95]))
