# side-by-side pieces with the seam in the middle, and the measured brightness step. usage: join.py S left right out
import sys; sys.path.insert(0,sys.argv[1]+'/bl/py'); import numpy as np
from PIL import Image
S,a,b,o=sys.argv[1:5]; A,B=[np.load(f'{S}/far/{k}/clean.npy')[::-1] for k in (a,b)]; f=lambda c:np.clip(c*1.5,0,1)**(1/2.2)
al=(A[:,-4:,3].min(1)>.9)&(B[:,:4,3].min(1)>.9); l=lambda q:np.log(q[...,:3].mean(-1)+.005); d=l(B[:,:6]).mean(1)-l(A[:,-6:]).mean(1); r=l(A[:,-6:]).mean(1)-l(A[:,-12:-6]).mean(1); print('across the join: mean step',round(float(d[al].mean()),3),'spread',round(float(d[al].std()),3),'| same distance inside a piece:',round(float(r[al].mean()),3),round(float(r[al].std()),3))
Image.fromarray((f(np.concatenate([A[-900:,-420:,:3],B[-900:,:420,:3]],1))*255).astype(np.uint8)).save(o)
