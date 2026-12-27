import bpy,sys,numpy as np
A=sys.argv[sys.argv.index('--')+1:]
im=bpy.data.images.load(A[0]); a=np.zeros(im.size[0]*im.size[1]*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(im.size[1],im.size[0],4)[...,:3]; np.save(A[1],a[im.size[1]//2-int(im.size[1]*.03):].astype(np.float16)); print('sky',a.shape)
