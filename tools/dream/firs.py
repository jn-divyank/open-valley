# Grows two full, cone-shaped firs from the scanned branch pictures (the first valley's firs were bare poles up close). usage: firs.py <scratch>
import sys; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np
def fir(name,top,base,wide,seed):
    r=np.random.default_rng(seed); P,N,U,A,T=[],[],[],[],[]; b=0; Y=np.array([0,1.,0])
    def add(p,n,u,a,t):
        nonlocal b
        P.append(np.array(p)); N.append(np.array(n)); U.append(np.array(u)); A.append(np.array(a)); T.append(np.array(t)+b); b+=len(p)
    # trunk
    ys=[-.6,.0,.5,2.,5.,9.,top*.93]; q=[y for y in ys if y<=top*.93]; ns=8; p=[];n=[];u=[];t=[]
    for i,y in enumerate(q):
        R=.017*top*(1-max(y,0)/top)**.9+.012+(.10*np.exp(-max(y,0)/.35))
        for k in range(ns+1): a=k/ns*2*np.pi; p.append([np.cos(a)*R,y,np.sin(a)*R]); n.append([np.cos(a),.05,np.sin(a)]); u.append([k/ns*1.,-y/2.2])
    for i in range(len(q)-1):
        for k in range(ns): c=i*(ns+1)+k; t+=[[c,c+ns+1,c+1],[c+1,c+ns+1,c+ns+2]]
    add(p,n,u,[[200,0,0,11]]*len(p),t)
    def card(o,az,el,L,W,k,curl,fold,sw):
        # a branch: root to tip in two bends, folded like a shallow roof along its stem
        out=np.array([np.cos(az),0,np.sin(az)]); side=np.array([-np.sin(az),0,np.cos(az)]); pts=[o]; e=el
        for j in range(2): pts.append(pts[-1]+(out*np.cos(e)+Y*np.sin(e))*L/2); e+=curl
        p=[];n=[];u=[];a=[]
        for j,c in enumerate(pts):
            f=j/2; w=W*(1-.0*f)
            for s in (-1,0,1):
                p.append(c+side*s*w*np.cos(fold)-Y*abs(s)*w*np.sin(fold)); nn=Y*.75+out*(.35+.35*f)+side*s*.35; n.append(nn/np.linalg.norm(nn)); u.append([(k%2+.012+.976*f)/2,((k>>1)+.5+s*.488)/2]); a.append([255,int(sw*(.25+.75*f)),1,4])
        g=[]
        for j in range(2):
            for s in range(2): c=j*3+s; g+=[[c,c+3,c+1],[c+1,c+3,c+4]]
        add(p,n,u,a,g)
    y=base; k=0
    while y<top*.965:
        f=(y-base)/(top-base); L=wide*(1-f)**.82+.16; m=6 if f<.45 else 5 if f<.8 else 4; ph=r.random()*6.28
        for i in range(m):
            l=L*(.8+.36*r.random())*(.82 if f<.06 else 1); el=np.interp(f,[0,.3,.7,1],[-.42,-.22,.12,.75])+r.normal()*.07
            card(np.array([0,y+r.normal()*.07*(1-f)+.02,0]),ph+(i+r.normal()*.12)/m*6.283,el,l,l*(.40+.10*r.random()),int(r.integers(3)),.20+.1*r.random(),.20+.18*r.random(),60+150*f)
        y+=np.interp(f,[0,1],[.62,.24])*top/15*(.88+.24*r.random())
    for i in range(3): card(np.array([0,top*.915,0]),i*2.09,1.47,top*.085,top*.018,2,.02,.1,215)   # the leader, pointing up
    P,N,U,A,T=map(np.concatenate,(P,N,U,A,T)); print(name,len(P),'verts',len(T),'tris'); np.savez(S+f'/near/{name}.npz',p=P.astype(np.float32),n=N.astype(np.float32),uv=U.astype(np.float32),ad=A.astype(np.uint8),t=T.astype(np.uint32))
fir('fira',15.,1.9,2.9,3); fir('firb',12.5,1.6,2.7,8)
