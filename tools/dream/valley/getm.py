import sys,json,os,urllib.request as U,concurrent.futures as cf
S=sys.argv[1]; res=sys.argv[2]; UA={'User-Agent':'vr-environment-builder/1.0'}; get=lambda u:U.urlopen(U.Request(u,headers=UA),timeout=90).read()
def one(a):
    j=json.loads(get('https://api.polyhaven.com/files/'+a))
    if 'gltf' in j:
        g=j['gltf'][res]['gltf']; d=f'{S}/ph/{a}'; os.makedirs(d+'/textures',exist_ok=True); open(f'{d}/{a}.gltf','wb').write(get(g['url'])); n=0
        for k,v in g['include'].items(): b=get(v['url']); n+=len(b); open(f'{d}/{k}','wb').write(b)
        return a,round(n/1e6,1)
    d=f'{S}/ph/tex2'; os.makedirs(d,exist_ok=True); n=0
    for k,ks in (('diff',('Diffuse','diff','col_01','coll1')),('nor',('nor_gl',)),('arm',('arm',)),('disp',('Displacement',))):
        t=next((j[x] for x in ks if x in j),None)
        if t and res in t: f='jpg' if 'jpg' in t[res] else 'png'; b=get(t[res][f]['url']); n+=len(b); open(f'{d}/{a}_{k}.{f}','wb').write(b)
    return a,round(n/1e6,1)
with cf.ThreadPoolExecutor(5) as ex:
    for r in ex.map(one,sys.argv[3:]): print(*r)
