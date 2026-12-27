# Turns a scanned tree into a light far-view model: every twig becomes two small crossed, coloured leaves; trunk and branches are thinned.
import sys,json; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
name,mi,out,budget=sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]); D=f'{S}/ph/{name}/'; j=json.load(open(D+name+'.gltf')); buf=np.memmap(D+j['buffers'][0]['uri'],np.uint8,'r')
def acc(i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']]; n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]; o=v.get('byteOffset',0)+a.get('byteOffset',0); return np.frombuffer(buf[o:o+a['count']*n*t().nbytes].tobytes(),t).reshape(-1,n)
V=[];F=[];Cc=[];K=[]; nv=0; rng=np.random.default_rng(5)
def add(v,f,c,k):
    global nv; V.append(v.astype(np.float32)); F.append((f+nv).astype(np.int32)); Cc.append(c.astype(np.float32)); K.append(np.full(len(v),k,np.uint8)); nv+=len(v)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
for p in j['meshes'][mi]['primitives']:
    m=j['materials'][p['material']]; P=acc(p['attributes']['POSITION']); U=acc(p['attributes']['TEXCOORD_0']) if 'TEXCOORD_0' in p['attributes'] else np.zeros((len(P),2),np.float32); I=acc(p['indices']).reshape(-1,3).astype(np.int64)
    im=j['images'][j['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri']; T=np.asarray(Image.open(D+im).convert('RGB').resize((512,512)),np.float32)/255; tx=lambda u:lin(T[(np.mod(u[:,1],1)*511).astype(int),(np.mod(u[:,0],1)*511).astype(int)])
    leaf=m.get('alphaMode')=='BLEND'
    if not leaf:
        # weld onto a grid: keeps the shape of trunks and limbs with few faces
        q=0.05 if 'trunk' in m['name'] else 0.07; key=np.round(P/q).astype(np.int64); _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); inv=inv.ravel(); f=inv[I]; ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); f=np.unique(np.sort(f[ok],1),axis=0) if ok.any() else f[:0]; add(P[first],f,tx(U[first]),1); print(m['name'],len(I),'->',len(f)); continue
    # weld by position so each twig is one piece
    key=np.round(P/0.0005).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.ravel(); n=inv.max()+1; e=inv[I]; g=coo_matrix((np.ones(len(I)*2,np.int8),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(n,n)); nc,lab=connected_components(g,False); L=lab[inv]; cnt=np.bincount(L,minlength=nc); print(m['name'],'tris',len(I),'twigs',nc,'verts/twig',np.median(cnt))
    A=[f for f in __import__('os').listdir(D) if 'alpha' in f]; al=np.asarray(Image.open(D+A[0]).convert('L').resize((512,512)),np.float32)/255 if A else np.ones((512,512)); print('mean alpha',al.mean())
    # split big pieces into chunks of the wanted size along their own axis
    tot=min(budget,40000); per=max(1,int(round(tot/nc))); s=np.c_[[np.bincount(L,P[:,k],nc) for k in range(3)]].T/cnt[:,None]; X=P-s[L]
    M=np.zeros((nc,3,3)); 
    for a in range(3):
        for b in range(a,3): M[:,a,b]=M[:,b,a]=np.bincount(L,X[:,a]*X[:,b],nc)/cnt
    w,E=np.linalg.eigh(M); ax=E[:,:,2]; t=np.einsum('ij,ij->i',X,ax[L]); lo=np.full(nc,1e9); hi=-lo; np.minimum.at(lo,L,t); np.maximum.at(hi,L,t); b=np.clip(((t-lo[L])/np.maximum(hi-lo,1e-6)[L]*per).astype(int),0,per-1); L2=L*per+b; N=nc*per; cn=np.bincount(L2,minlength=N); keep=cn>3
    s=np.stack([np.bincount(L2,P[:,k],N) for k in range(3)],1)/np.maximum(cn,1)[:,None]; X=P-s[L2]
    M=np.zeros((N,3,3))
    for a in range(3):
        for b2 in range(a,3): M[:,a,b2]=M[:,b2,a]=np.bincount(L2,X[:,a]*X[:,b2],N)/np.maximum(cn,1)
    w,E=np.linalg.eigh(M); ids=np.where(keep)[0]; f=1.
    if len(ids)>tot: f=tot/len(ids); ids=rng.choice(ids,tot,False)
    r=np.sqrt(np.maximum(w[ids],0))*1.75*np.sqrt(.62)/np.sqrt(f); a1=E[ids][:,:,2]*r[:,2:3]; a2=E[ids][:,:,1]*np.maximum(r[:,1:2],r[:,2:3]*.22); a3=E[ids][:,:,0]*np.maximum(r[:,0:1],r[:,2:3]*.22); c=s[ids]
    col=tx(U); ok=al[(np.mod(U[:,1],1)*511).astype(int),(np.mod(U[:,0],1)*511).astype(int)]>.5; cc=np.stack([np.bincount(L2[ok],col[ok,k],N) for k in range(3)],1)/np.maximum(np.bincount(L2[ok],minlength=N),1)[:,None]; av=col[ok].mean(0); cc=np.where(cc.sum(1,keepdims=True)>0,cc,av)[ids]
    n=len(ids); v=np.concatenate([np.stack([c-a1,c+a2*1.1-a1*.15,c+a1*1.15,c-a2*1.1-a1*.15],1),np.stack([c-a1*.9,c+a3*1.1,c+a1,c-a3*1.1],1)],0).reshape(-1,3); q=np.arange(2*n)*4; add(v,np.r_[np.c_[q,q+1,q+2],np.c_[q,q+2,q+3]],np.repeat(np.r_[cc,cc],4,0),0); print('leaves',2*n,'avg colour',av)
V=np.concatenate(V);F=np.concatenate(F); V-=[np.median(V[np.concatenate(K)==1][:,0]),V[:,1].min(),np.median(V[np.concatenate(K)==1][:,2])]; np.savez(f'{S}/far/{out}.npz',v=V,f=F,c=np.concatenate(Cc),k=np.concatenate(K)); print(out,'height',V[:,1].max(),'tris',len(F))
