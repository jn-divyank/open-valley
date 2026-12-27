import json,sys,os,re,urllib.request as U,concurrent.futures as cf
OUT=sys.argv[1]; UA={'User-Agent':'vr-environment-builder/1.0'}
def get(u):
    for k in range(4):
        try: return U.urlopen(U.Request(u,headers=UA),timeout=60).read()
        except Exception as e:
            if k==3: raise
def items(c,bb):
    u=f'https://data.geo.admin.ch/api/stac/v0.9/collections/{c}/items?bbox={bb}&limit=100'; best={}
    while u:
        d=json.loads(get(u))
        for f in d['features']:
            m=re.search(r'_(\d{4})_(\d{4})-(\d{4})$',f['id'])
            if not m: continue
            y,e,n=map(int,m.groups())
            for a in f['assets'].values():
                h=a['href']
                if h.endswith('.tif'):
                    g=re.search(r'_(0\.1|0\.5|2)_2056',h).group(1); k=(e,n,g)
                    if k not in best or best[k][0]<y: best[k]=(y,h)
        u=next((l['href'] for l in d.get('links',[]) if l['rel']=='next'),None)
    return best
def job(a):
    p,h=a
    if os.path.exists(p): return 0
    b=get(h); open(p+'.t','wb').write(b); os.rename(p+'.t',p); return len(b)
bb='7.83,46.475,8.005,46.635'
with cf.ThreadPoolExecutor(3) as ex: A,I,D=ex.map(lambda c:items(c,bb),['ch.swisstopo.swissalti3d','ch.swisstopo.swissimage-dop10','ch.swisstopo.swisssurface3d-raster'])
jobs=[(f'{OUT}/alti_{e}_{n}.tif',v[1]) for (e,n,g),v in A.items() if g=='2']+[(f'{OUT}/img_{e}_{n}.tif',v[1]) for (e,n,g),v in I.items() if g=='2']
jobs+=[(f'{OUT}/dsm_{e}_{n}.tif',v[1]) for (e,n,g),v in D.items() if 2634<=e<=2637 and 1155<=n<=1162]
print(len(jobs),'files')
with cf.ThreadPoolExecutor(8) as ex: print(round(sum(ex.map(job,jobs))/1e6),'MB')
