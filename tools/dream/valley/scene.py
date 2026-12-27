# Builds the valley in Blender and renders it. args: S out width samples x0 x1 y0 y1 (crop, 0-1) 
import bpy,sys,math,numpy as np,time,mathutils,os
A=sys.argv[sys.argv.index('--')+1:]; S,out=A[0],A[1]; Wd,spp=int(A[2]),int(A[3]); crop=[float(v) for v in A[4:8]] if len(A)>7 else [0,1,0,1]; MODE=A[8] if len(A)>8 else 'bg'; t0=time.time(); log=lambda *a:print('%5.1fs'%(time.time()-t0),*a,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); import addon_utils; addon_utils.enable('cycles'); sc=bpy.context.scene; sc.render.engine='CYCLES'; cy=sc.cycles
f=open(S+'/far/grid.bin','rb'); w,h=np.fromfile(f,np.int32,2); n=w*h; Q=np.fromfile(f,np.float32,n*3).reshape(n,3); D=np.fromfile(f,np.float32,n); C=np.fromfile(f,np.uint8,n*4).reshape(n,4)
B=lambda q:np.stack([q[:,0],-q[:,2],q[:,1]],1)  # x east, y north, z up
def mesh(name,V,F,cols=None,smooth=True):
    m=bpy.data.meshes.new(name); m.vertices.add(len(V)); m.vertices.foreach_set('co',V.astype(np.float32).ravel()); k=F.shape[1]; m.loops.add(F.size); m.loops.foreach_set('vertex_index',F.astype(np.int32).ravel()); m.polygons.add(len(F)); m.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); m.polygons.foreach_set('loop_total',np.full(len(F),k,np.int32))
    if smooth: m.polygons.foreach_set('use_smooth',np.ones(len(F),bool))
    if cols is not None: a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[cols,np.ones(len(cols))].astype(np.float32).ravel())
    m.update(); o=bpy.data.objects.new(name,m); return o
def mat(name,leaf=0,hue=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; O=N('ShaderNodeOutputMaterial'); at=N('ShaderNodeAttribute'); at.attribute_name='Col'; src=at.outputs['Color']
    if hue:
        oi=N('ShaderNodeObjectInfo'); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; t.links.new(src,mx.inputs[6]); t.links.new(oi.outputs['Color'],mx.inputs[7]); src=mx.outputs[2]
    d=N('ShaderNodeBsdfDiffuse'); t.links.new(src,d.inputs[0]); last=d.outputs[0]
    if leaf: tr=N('ShaderNodeBsdfTranslucent'); t.links.new(src,tr.inputs[0]); ms=N('ShaderNodeMixShader'); ms.inputs[0].default_value=leaf; t.links.new(last,ms.inputs[1]); t.links.new(tr.outputs[0],ms.inputs[2]); last=ms.outputs[0]
    t.links.new(last,O.inputs[0]); return m
# visible, detailed terrain
idx=np.where(D>0)[0]; mp=np.full(n,-1,np.int64); mp[idx]=np.arange(len(idx)); r,c=np.divmod(np.arange(n-w),w); a=np.arange(n-w); b=r*w+(c+1)%w; q=np.stack([a,b,b+w,a+w],1); d=D[q]; ok=(d>0).all(1); F=mp[q[ok]]; lin=(C[idx,:3]/255.)**2.2
T=mesh('terrain',B(Q[idx]),F,lin,False); T.data.materials.append(mat('ground')); T.visible_camera=MODE=='bg'; sc.collection.objects.link(T); log('terrain',len(idx),len(F)); 
NN=np.fromfile(f,np.float32,n*3).reshape(n,3); ledge=np.where((D>0)&(D<2600)&(NN[:,1]>.55)&(Q[:,1]>3)&(C[:,1]>C[:,0]*1.12))[0]; wgt=(D[ledge]/500.)**2; rl_=np.random.default_rng(4); nl=min(len(ledge),30000); LP=Q[ledge[rl_.choice(len(ledge),nl,False,wgt/wgt.sum())]]; log('ledges',len(ledge)); del Q,q,d,NN
# coarse whole valley, pulled inwards: blocks light and bounces it, never seen
Z=np.fromfile(S+'/geo/H.raw',np.float32).reshape(9500,7500); px,py,L=3560,3600,870; 
def coarse(nm,rad,st,hole,kk):
    ys=np.arange(max(0,py-rad),min(9500,py+rad),st); xs=np.arange(max(0,px-rad),min(7500,px+rad),st); z=Z[np.ix_(ys,xs)]-L; gy,gx=np.gradient(z,st*2.); s=np.sqrt(gx*gx+gy*gy+1); k=kk; X,Y=np.meshgrid((xs-px)*2.,(ys-py)*2.); V=np.stack([X+gx/s*k,-(Y+gy/s*k),z-k/s],-1).reshape(-1,3); H,W=z.shape; i=(np.arange(H-1)[:,None]*W+np.arange(W-1)).ravel(); F=np.stack([i,i+W,i+W+1,i+1],1); g=(z.ravel()>-500); ok=g[F].all(1); R=np.maximum(abs(X),abs(Y)).ravel(); 
    if hole: ok&=~(R[F].max(1)<hole)
    o=mesh(nm,np.c_[V[:,:2],np.maximum(V[:,2],-900)],F[ok],np.full((len(V),3),[.13,.13,.105])); o.data.materials.append(GM); o.visible_camera=MODE=='bg'; sc.collection.objects.link(o); log(nm,ok.sum())
GM=mat('coarse'); coarse('near',1100,3,0,13.); coarse('mid',3500,16,2100,30.); 
# trees
E0,N1=2629000,1166000; t=np.load(S+'/geo/trees.npy'); x=(t[:,0]-E0)/2; y=(N1-t[:,1])/2; z=Z[y.astype(int),x.astype(int)]-L; X,Y=(x-px)*2,-(y-py)*2; ds=np.hypot(X,Y); hx=(Z[y.astype(int),x.astype(int)+2]-Z[y.astype(int),x.astype(int)-2])/8; hy=(Z[y.astype(int)+2,x.astype(int)]-Z[y.astype(int)-2,x.astype(int)])/8; keep=(np.hypot(hx,hy)<1.9)&(z>1.0)&(ds>90)&(ds<3600)
# line of sight from the island
rng=np.random.default_rng(2); vis=np.ones(len(t),bool); top=z+t[:,2]
for k in np.linspace(.04,.985,90):
    gz=Z[np.clip((y-(y-py)*(1-k)).astype(int),0,9499),np.clip((x-(x-px)*(1-k)).astype(int),0,7499)]-L; vis&=~(gz>8+(top+14-8)*k)
keep&=vis; sel=np.where(keep)[0]; log('trees',len(sel),'of',len(t))
TM=mat('leaf',.45,True); src=[]; info=[('fa',19.06),('fb',14.47),('fc',14.6),('ta',4.55)]; bands=[(0,1e9)]
for nm,hh in info:
    k=np.load(f'{S}/far/{nm}.npz'); cc=k['c'].copy(); leaf=k['k']==0; m0=cc[leaf].mean(0); tgt=np.array([.085,.125,.036]) if nm!='ta' else np.array([.15,.215,.045]); l=cc[leaf].mean(1,keepdims=True)/m0.mean(); cc[leaf]=tgt*(.35+.65*l)*(cc[leaf]/m0)**.35; o=mesh(nm,B(k['v']),k['f'],cc,False); o.data.materials.append(TM); src.append(o.data)
col=bpy.data.collections.new('trees'); sc.collection.children.link(col); con=(t[sel,3]+t[sel,4]+t[sel,5]); br=t[sel,4]/np.maximum(t[sel,3],1)
for j,i in enumerate(sel):
    H=t[i,2]; dec=rng.random()<(.10+.55*(br[j]>1.12)*(con[j]>230)) and H<26; k=3 if dec else int(rng.integers(0,3)); s=H/info[k][1]; wd=(1.0 if dec else .95+.35*rng.random()); wd=max(wd*s,s*.8) ; o=bpy.data.objects.new('t',src[k]); wx=min(wd,1.7*s); o.matrix_world=mathutils.Matrix.LocRotScale((X[i],Y[i],z[i]-.4),mathutils.Euler((rng.normal(0,.03),rng.normal(0,.03),rng.random()*6.283)),(wx,wx,s)); v=.72+.62*rng.random(); g=rng.random(); o.color=(v*(.85+.45*g),v,v*(.8+.3*(1-g)),1); o.visible_camera=MODE=='bg'; col.objects.link(o)

for p in LP:
    if p[0]**2+p[2]**2<90**2: continue
    bush=rng.random()<.62; k=3 if bush else int(rng.integers(0,3)); H=(2+4*rng.random()) if bush else (5+10*rng.random()**1.6); s=H/info[k][1]; o=bpy.data.objects.new('l',src[k]); wx=s*(1.5 if bush else 1.2); o.matrix_world=mathutils.Matrix.LocRotScale((float(p[0]),float(-p[2]),float(p[1])-.3-(1.2*s if bush else 0)),mathutils.Euler((0,0,rng.random()*6.283)),(wx,wx,s)); v=.6+.6*rng.random(); g=rng.random(); o.color=(v*(.85+.45*g),v,v*.9,1); o.visible_camera=MODE=='bg'; col.objects.link(o)
log('trees placed')
# floating islands
def blossom():
    k=np.load(f'{S}/far/ta.npz'); cc=k['c'].copy(); leaf=k['k']==0; l=cc[leaf].mean(1,keepdims=True)/cc[leaf].mean(); cc[leaf]=np.array([.80,.44,.55])*(.5+.5*l); o=mesh('tp',B(k['v']),k['f'],cc,False); o.data.materials.append(TM); return o.data
if MODE=='isl':
    TP=blossom(); f=open(S+'/far/isl.bin','rb'); cnt=int(np.fromfile(f,np.int32,1)[0]); only=[int(v) for v in A[9].split(',')] if len(A)>9 else None
    for ii in range(cnt):
        nu,nv=np.fromfile(f,np.int32,2); ce=np.fromfile(f,np.float32,5); m=nu*nv; q=np.fromfile(f,np.float32,m*3).reshape(m,3); cc=np.fromfile(f,np.uint8,m*4).reshape(m,4); nn=np.fromfile(f,np.float32,m*3).reshape(m,3)
        if only and ii+1 not in only: continue
        a=np.arange(m-nu); rr=a//nu; b=rr*nu+(a+1)%nu; F=np.stack([a,b,b+nu,a+nu],1); o=mesh('isl%d'%ii,B(q),F,(cc[:,:3]/255.)**2.2); o.data.materials.append(bpy.data.materials['ground']); sc.collection.objects.link(o)
        R=ce[3]; rg=np.random.default_rng(int(ce[4])*7); cand=np.where((np.arange(m)//nu>4)&(np.arange(m)//nu<nv*.285)&(abs(nn[:,1])>.74))[0]; p=q[cand]; rad=np.hypot(p[:,0]-ce[0],p[:,2]-ce[2]); got=[]; want=int(9+R*1.35)
        for j in rg.permutation(len(cand))[:6000]:
            if len(got)>=want: break
            H=(5.5+min(R,50)*.13)*(.7+.75*rg.random()); 
            if all((p[j,0]-g[0])**2+(p[j,2]-g[2])**2>((H+g[3])*.17)**2 for g in got): got.append((p[j,0],p[j,1],p[j,2],H))
        for x,y,z_,H in got:
            pk=rg.random()<.42; k=0 if pk else int(rg.integers(0,3)); H*=.72 if pk else 1.25; s=H/(4.55 if pk else info[k][1]); o=bpy.data.objects.new('it',TP if pk else src[k]); wx=s*(1.05 if pk else 1.25); o.matrix_world=mathutils.Matrix.LocRotScale((x,-z_,y-.35),mathutils.Euler((0,0,rg.random()*6.28)),(wx,wx,s)); v=.85+.4*rg.random(); o.color=(v,v,v,1); col.objects.link(o)
        log('island',ii+1,len(got),'trees')
# light
W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']; env=W.node_tree.nodes.new('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(S+'/hdr/citrus_orchard_road_puresky_2k.hdr'); mp_=W.node_tree.nodes.new('ShaderNodeMapping'); tc_=W.node_tree.nodes.new('ShaderNodeTexCoord'); W.node_tree.links.new(tc_.outputs['Generated'],mp_.inputs[0]); W.node_tree.links.new(mp_.outputs[0],env.inputs[0]); W.node_tree.links.new(env.outputs[0],bg.inputs[0]); px_=np.zeros(env.image.size[0]*env.image.size[1]*4,np.float32); env.image.pixels.foreach_get(px_); I=px_.reshape(env.image.size[1],env.image.size[0],4)[...,:3]; H_,W_=I.shape[:2]; up=I[H_//2:]; el_=(np.arange(H_//2)+.5)/(H_//2)*np.pi/2; irr=(np.clip(up,0,30)*np.sin(el_)[:,None,None]*np.cos(el_)[:,None,None]).sum((0,1))*(np.pi/2/(H_//2))*(2*np.pi/W_); j=np.unravel_index(np.argmax(I.sum(2)),I.shape[:2]); saz=180+((j[1]+.5)/W_-.5)*360*-1; log('sky light on flat ground',irr,'brightest at column',j[1]/W_,'row',j[0]/H_)
SUN_AZ,SUN_EL=48,28; mp_.inputs['Rotation'].default_value=(0,0,math.radians(float(os.environ.get('SKYROT','0')))); bg.inputs[1].default_value=float(os.environ.get('SKYK','1.0'))
sun=bpy.data.objects.new('sun',bpy.data.lights.new('sun','SUN')); sun.data.energy=float(os.environ.get('SUNK','4.2')); sun.data.angle=math.radians(.6); sun.data.color=(1,.76,.50); az,el=math.radians(SUN_AZ),math.radians(SUN_EL); dv=mathutils.Vector((-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),-math.sin(el))); sun.rotation_euler=dv.to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(sun)
# lake bounce plane
wp=mesh('lake',np.array([[-4000,-4000,0],[4000,-4000,0],[4000,4000,0],[-4000,4000,0]],float),np.array([[0,1,2,3]]),np.full((4,3),[.05,.09,.09])); wp.data.materials.append(GM); wp.visible_camera=False; sc.collection.objects.link(wp)
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera=cam; cam.data.type='PANO'; cam.data.clip_end=60000; cam.data.clip_start=.1; k=cam.data.cycles if hasattr(cam.data,'cycles') and hasattr(cam.data.cycles,'panorama_type') else cam.data; k.panorama_type='EQUIRECTANGULAR'; e0,e1=-2.,64.; k.latitude_min=math.radians(e0); k.latitude_max=math.radians(e1); k.longitude_min=-math.pi; k.longitude_max=math.pi
cam.location=(0,0,8); cam.rotation_euler=(math.pi/2,0,math.pi)  # centre of picture looks south
sc.render.resolution_x=Wd; sc.render.resolution_y=round(Wd*(e1-e0)/360); sc.render.use_border=crop!=[0,1,0,1]; sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=crop
cy.device='CPU'; cy.samples=spp; cy.use_adaptive_sampling=bool(os.environ.get("ADAPT")); cy.adaptive_threshold=float(os.environ.get("ADAPT") or .1); cy.adaptive_min_samples=5; cy.max_bounces=2; cy.diffuse_bounces=2; cy.use_denoising=False; cy.sample_clamp_indirect=4; cy.use_auto_tile=False; sc.render.film_transparent=True; sc.render.threads_mode='AUTO'; cy.debug_bvh_type='STATIC_BVH'; cy.pixel_filter_type='BLACKMAN_HARRIS'
vl=sc.view_layers[0]; vl.use_pass_z=True; vl.use_pass_position=False; vl.use_pass_normal=True; vl.use_pass_diffuse_color=True
sc.use_nodes=True; t=sc.node_tree; rl=t.nodes['Render Layers'] if 'Render Layers' in t.nodes else t.nodes.new('CompositorNodeRLayers'); 
for nm in ('Image','Depth','Normal','DiffCol'):
    fo=t.nodes.new('CompositorNodeOutputFile'); fo.base_path=out; fo.format.file_format='OPEN_EXR'; fo.format.color_depth='32'; fo.format.color_mode='RGBA'; fo.format.exr_codec='ZIP'; fo.file_slots[0].path=nm+'_'; t.links.new(rl.outputs[nm],fo.inputs[0])
os.makedirs(out,exist_ok=True); sc.render.image_settings.file_format='PNG'; sc.render.filepath=out+'/preview.png'
log('ready'); bpy.ops.render.render(write_still=True); log('rendered')
for nm in ('Image','Depth','Normal','DiffCol'):
    im=bpy.data.images.load(f'{out}/{nm}_0001.exr'); im.colorspace_settings.name='Non-Color'; a=np.zeros(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4); np.save(f'{out}/{nm}.npy',a if nm=='Image' else a[...,:1] if nm=='Depth' else a[...,:3]); os.remove(f'{out}/{nm}_0001.exr')
log('done')
