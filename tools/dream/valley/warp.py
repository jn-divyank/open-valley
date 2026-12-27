# impossible geography: raise the terrain, far peaks most. usage: warp.py S E N lake exag boostS boostElse
import sys; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np
E,N,L,ex,bs,be=map(float,sys.argv[2:8]); G=S+'/geo/'; H=np.load(G+'H2.npy'); E0,N1=np.load(G+'org.npy'); h,w=H.shape
x=((np.arange(w)*2+1+E0-E)[None,:]).astype(np.float32); y=((N1-np.arange(h)*2-1-N)[:,None]).astype(np.float32); d=np.sqrt(x*x+y*y); az=np.degrees(np.arctan2(x,y))%360
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
south=ss(100,140,az)*ss(235,200,az); f=ex*(1+ss(2200,6500,d)*(be+(bs-be)*south))
z=(H-L)*f+L; z[np.isnan(z)]=-1e9; z[H<L]=(H-L)[H<L]+L; z.astype(np.float32).tofile(G+'H.raw'); np.save(G+'Hw.npy',z.astype(np.float32)); print('ok',z.max())
