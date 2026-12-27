# The island you walk on: shape, ground cover, where things stand. Writes near/isle.npz (used by the light baker and the page).
import sys; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np, json
from scipy.ndimage import gaussian_filter as g, map_coordinates as mc
from PIL import Image
N=768; EXT=72.0  # metres from the centre to the edge of the square
ax=(np.arange(N)+.5)/N*2*EXT-EXT; X,Z=np.meshgrid(ax,ax); rng=np.random.default_rng(21); px=2*EXT/N
def fld(s): f=g(rng.standard_normal((N,N)),s/px,mode='wrap'); return f/f.std()
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
th=np.arctan2(Z,X); r=np.hypot(X/1.28,Z)
# outline: long east-west, a cove on the south-west side, a headland south
edge=36+3.2*np.sin(th*3+1.1)+2.2*np.sin(th*5-.6)+1.6*np.sin(th*8+2.)+1.2*fld(6)
cove=np.exp(-(((X+20)/11)**2+((Z-29)/9)**2)); head=np.exp(-(((X-9)/9)**2+((Z-34)/11)**2)); edge=edge-13*cove+9*head
d=edge-r+.9*fld(3.2)   # metres inside the shore
beach=ss(.25,.75,np.exp(-(((X+21)/17)**2+((Z-23)/12)**2)))   # gentle side
rocky=(1-beach)
rise=np.where(d>0,1-np.exp(-d/ (3.0+9*beach)),0)
H=-4.5+ (4.5)*ss(-13,0,d)             # lake bed up to the waterline
H=H+rise*(2.5+.9*ss(4,20,d))          # low terrace
knoll=np.exp(-(((X-10)/13)**2+((Z-20)/12)**2)); back=np.exp(-(((X+4)/26)**2+((Z+22)/11)**2)); H+=knoll*1.5*ss(0,9,d)+back*2.8*ss(0,10,d)
bump=.38*fld(7)+.16*fld(3)+.05*fld(1.1); H+=bump*ss(0,6,d)*(1-.5*beach)
# stepped rock on the steep shores and the headland
rk=np.clip(rocky*ss(9,1.5,d)+ss(.62,.9,knoll)*.8*ss(.0,.9,fld(5)+.7),0,1)*ss(-6,-1,d); st=.9; q=(H+.5*fld(4)*.5)/st; f=q-np.floor(q); H=H*(1-rk*.75)+((np.floor(q)+ss(.25,.6,f))*st-.12*fld(1.3))*rk*.75+.10*fld(.7)*rk
H=np.where(d<-14,-4.5,H)
# paths: worn line from the beach through the meadow to the headland, the grove and the floating steps
P=[[(-20,19),(-12,12),(-3,8),(3,9),(8,15),(10,23),(10,30)],[(-3,8),(-8,-2),(-13,-12),(-8,-19)],[(-3,8),(5,6),(13,8.5),(20,13),(25.5,17.5)]]
def dist(P):
    D=np.full((N,N),1e9)
    for l in P:
        l=np.array(l,float); t=np.linspace(0,len(l)-1,80); c=np.stack([np.interp(t,np.arange(len(l)),l[:,k]) for k in (0,1)],1); k=np.ones(9)/9; c=np.stack([np.convolve(np.pad(c[:,i],4,'edge'),k,'valid') for i in (0,1)],1)
        for a,b in zip(c[:-1],c[1:]): e=b-a; u=np.clip(((X-a[0])*e[0]+(Z-a[1])*e[1])/(e@e+1e-9),0,1); D=np.minimum(D,np.hypot(X-a[0]-u*e[0],Z-a[1]-u*e[1]))
    return D
pd=dist(P)+.25*fld(1.6); pm=ss(.8,.2,pd); Hs=g(H,1.6/px); H=H*(1-ss(2.6,.6,pd)*.85)+(Hs-.06)*ss(2.6,.6,pd)*.85
# start: a flat spot in the meadow looking south
s0=np.exp(-((X+1)**2+(Z-6)**2)/9); H=H*(1-s0*.6)+(g(H,3/px))*s0*.6
gy,gx=np.gradient(H,px); sl=np.hypot(gx,gy)
rock=np.clip(ss(.62,1.05,sl)+rk*ss(.32,.62,sl)*.9+rk*.35*ss(.2,1,fld(2.2)),0,1); peb=ss(1.35,.55,H+.25*fld(2))*(1-rock*.8); path=pm*(1-peb)*(1-rock*.6); dry=ss(-.2,1.1,fld(9)+.5*fld(2.5))*.6; grass=np.clip(1-rock-peb-path*.95,0,1)
np.savez_compressed(S+'/near/isle.npz',H=H.astype(np.float32),rock=rock.astype(np.float32),peb=peb.astype(np.float32),path=path.astype(np.float32),dry=dry.astype(np.float32),grass=grass.astype(np.float32),d=d.astype(np.float32),EXT=EXT)
im=np.zeros((N,N,3)); im+=rock[...,None]*[.55,.53,.5]+peb[...,None]*[.62,.6,.62]+path[...,None]*[.55,.42,.28]+grass[...,None]*[.25,.42,.16]; sh=np.clip((-gx*.55-(-gy)*-.5+.75)/np.sqrt(1+sl**2),0,1.2); im*=(.35+.8*sh)[...,None]; im[H<0]=im[H<0]*.3+np.array([.08,.24,.3])*(1+H[H<0]/8)[...,None]; Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(S+'/live/isle.png'); 
from collections import Counter
print('high',H.max(),'land m2',(H>0).sum()*px*px,'start',mc(H,[[ (6+EXT)/px],[(-1+EXT)/px]],order=1),'headland',mc(H,[[(29+EXT)/px],[(10+EXT)/px]],order=1),'walkable share',(sl[H>0]<.8).mean())
