import sys,os,re,glob; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np, tifffile
from PIL import Image
from concurrent.futures import ThreadPoolExecutor as T
G=S+'/geo/'; k=[tuple(map(int,re.findall(r'_(\d+)_(\d+)',f)[0])) for f in glob.glob(G+'alti_*.tif')]; e0,e1=min(a for a,_ in k),max(a for a,_ in k); n0,n1=min(b for _,b in k),max(b for _,b in k); print(e0,e1,n0,n1)
W,Hh=(e1-e0+1)*500,(n1-n0+1)*500; H=np.full((Hh,W),np.nan,np.float32); C=np.zeros((Hh,W,3),np.uint8)
def do(p):
    e,n=p; x=(e-e0)*500; y=(n1-n)*500; a=tifffile.imread(G+f'alti_{e}_{n}.tif').astype(np.float32); a[a<0]=np.nan; H[y:y+500,x:x+500]=a
    try: C[y:y+500,x:x+500]=tifffile.imread(G+f'img_{e}_{n}.tif')[:500,:500,:3]
    except Exception as x_: print(p,x_)
with T(2) as ex: list(ex.map(do,k))
np.save(G+'H2.npy',H); np.save(G+'C2.npy',C); np.save(G+'org.npy',np.array([e0*1000,(n1+1)*1000]))  # row0 = north edge
s=6; h=H[::s,::s]; gy,gx=np.gradient(np.nan_to_num(h,nan=1000),2*s); nz=1/np.sqrt(gx*gx+gy*gy+1); sh=np.clip((-gx*-.6+ -gy*-.5*-1+.6)*nz,0,1); Image.fromarray((sh*255).astype(np.uint8)).save(S+'/live/hs.png'); Image.fromarray(C[::s,::s]).save(S+'/live/ortho.jpg',quality=85); print(h.shape,np.nanmin(H),np.nanmax(H))
# valley floor profile
for n in range(1163000,1154000,-1000):
    r=int(((n1+1)*1000-n)/2); xs=slice(int((2634000-e0*1000)/2),int((2637500-e0*1000)/2)); row=H[r,xs]; j=np.nanargmin(row); print(n,'floor',row[j],'at E',2634000+2*j)
