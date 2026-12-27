import sys,json,os,urllib.request as U; S=sys.argv[1]; sys.path.insert(0,S+'/bl/py')
import numpy as np, io, tifffile
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
UA={'User-Agent':'vr-environment-builder/1.0'}; get=lambda u:U.urlopen(U.Request(u,headers=UA),timeout=60).read()
for a in sys.argv[2:]:
    j=json.loads(get('https://api.polyhaven.com/files/'+a)); D=j.get('Displacement') or j.get('disp'); C=j.get('Diffuse') or j.get('diff')
    d=Image.open(io.BytesIO(get(D['2k']['png']['url'] if 'png' in D['2k'] else D['2k']['jpg']['url']))); d=np.asarray(d).astype(np.float32); d=d[...,0] if d.ndim>2 else d; d=np.asarray(Image.fromarray(d).resize((1024,1024),Image.BOX)); lo,hi=np.percentile(d,[1,99]); d=np.clip((d-lo)/(hi-lo),0,1)
    c=np.asarray(Image.open(io.BytesIO(get(C['2k']['jpg']['url']))).convert('RGB').resize((1024,1024),Image.BOX)); np.dstack([c.astype(np.float32)/255,d]).astype(np.float32).tofile(f'{S}/assets/t2/{a}.raw'); print(a,d.mean(),c.mean((0,1)))
