# Packs the lit near island for the page. usage: pack.py <scratch> <out>
import sys; S,OUT=sys.argv[1:3]; sys.path.insert(0,S+'/bl/py')
import numpy as np, gzip, json, os
from PIL import Image; from scipy.ndimage import gaussian_filter as g, distance_transform_edt as edt
G=np.load(S+'/near/geo.npz'); enc=lambda a:(np.sqrt(np.clip(a,0,1))*255+.5).astype(np.uint8)
def wr(n,*a): b=b''.join(np.ascontiguousarray(x).tobytes() for x in a); z=gzip.compress(b,9,mtime=0); open(f'{OUT}/{n}.bin','wb').write(z); print(n,round(len(z)/1e6,2),'MB')
s8=lambda a:np.clip(np.round(np.c_[a,np.zeros(len(a))] if a.shape[1]==3 else a,6)*127,-127,127).astype(np.int8); u8=lambda a:np.clip(np.round(a),0,255).astype(np.uint8)
# ground light: denoise the sky part, keep the sun edge crisper
m=np.load(S+'/near/q_mask.npy'); n=m.shape[0]; L=np.fromfile(S+'/near/l_ground.bin',np.float32).reshape(-1,4); I=np.zeros((n,n,4),np.float32); I[m]=L; k=m.astype(np.float32)
for c in range(4): sg=2.2 if c<3 else .75; w=g(k,sg)+1e-6; I[...,c]=np.where(m,g(I[...,c]*k,sg)/w,0)
idx=edt(~m,return_distances=False,return_indices=True); I=I[idx[0],idx[1]]; print('ground light mean',I[m].mean(0),'99%',np.percentile(I[m],99,axis=0)); o=enc(I); o[...,3]=(np.clip(I[...,3],0,1)*255).astype(np.uint8); Image.fromarray(o,'RGBA').save(S+'/near/light.png')
prev=np.clip((I[...,:3]+I[...,3:]*np.array([1.53,1.16,.76])*.6)*.5,0,1)**(1/2.2); Image.fromarray((prev*255).astype(np.uint8)).resize((768,768)).save(S+'/live/light.jpg')
H=G['H']; h16=np.clip((H+5)/14*65535,0,65535).astype(np.uint16); wr('ground',h16,s8(G['N'].reshape(-1,3)),np.stack([u8(G['w_'+k]*255) for k in ('rock','peb','path','dry')],-1),G['cl'].astype(np.uint8))
def light(n): L=np.fromfile(S+f'/near/l_{n}.bin',np.float32).reshape(-1,4); a=enc(L); a[:,3]=u8(L[:,3]*255); return a
P=G['RP'].astype(np.float32); T=G['RT'].astype(np.uint32); wr('rocks',np.array([len(P),T.size],np.uint32),P,G['RU'].astype(np.float32),s8(G['RQ']),light('rocks'),u8(G['RF']),T)
P=G['FP'].astype(np.float32); T=G['FT'].astype(np.uint32); wr('float',np.array([len(P),T.size],np.uint32),P,s8(G['FN']),light('float'),u8(G['FW']*255),T)
P=G['TP'].astype(np.float32); T=G['TT'].astype(np.uint32); D=G['TD']; wr('trees',np.array([len(P),T.size],np.uint32),P,G['TU'].astype(np.float32),s8(np.c_[G['TN'],G['TC']/255.]),light('trees'),D.astype(np.uint8),T)
W=json.load(open(S+'/near/world.json')); json.dump(W,open(OUT+'/world.json','w'),separators=(',',':'))
