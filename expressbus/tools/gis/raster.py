# reproject local source rasters to EPSG:5179 mosaics / per-tile arrays. usage: raster.py demA|demD|lc|s2 [part n]
import rasterio, numpy as np, sys, os, glob, json
from rasterio.warp import reproject, Resampling
from rasterio.transform import from_origin
os.environ['GDAL_CACHEMAX']='500'
kind=sys.argv[1]; b=np.array(json.load(open('btiles.json')))
E0=int(b[:,0].min()*2048-2048); E1=int(b[:,0].max()*2048+4096); N0=int(b[:,1].min()*2048-2048); N1=int(b[:,1].max()*2048+4096)
def warp(files,x0,y1,w,h,res,rs,dtype,bands=1,init=0):
    out=np.full((bands,h,w),init,dtype); tr=from_origin(x0,y1,res,res)
    for f in files:
        with rasterio.open(f) as d:
            from rasterio.warp import transform_bounds
            l,bm,r,t=transform_bounds(d.crs,'EPSG:5179',*d.bounds)
            if r<x0 or l>x0+w*res or t<y1-h*res or bm>y1: continue
            tmp=np.full((bands,h,w),init,dtype)
            reproject(rasterio.band(d,list(range(1,bands+1))),tmp,dst_transform=tr,dst_crs='EPSG:5179',resampling=rs,num_threads=2,src_nodata=0 if kind in('s2','lc') else None,dst_nodata=init)
            out=np.where(out==init,tmp,out)
    return out
if kind=='demA':   # 16 m
    # in strips to bound memory
    W=(E1-E0)//16; H=(N1-N0)//16; o=np.lib.format.open_memmap('dem16.npy','w+',np.float32,(H,W))
elif kind=='demD':
    m=70000//128*128; x0=E0-m; y1=N1+m; W=(E1-E0+2*m)//128; H=(N1-N0+2*m)//128
    a=warp(sorted(glob.glob('src/dem_*')),x0,y1,W,H,128,Resampling.average,np.float32)[0]
    np.save('dem128.npy',a); json.dump(dict(x0=x0,y1=y1,w=W,h=H),open('dem128.json','w')); print('dem128',a.shape,a.max())
if kind in('demA','lc'):
    res=16 if kind=='demA' else 8; W=(E1-E0)//res; H=(N1-N0)//res
    if kind=='lc': o=np.lib.format.open_memmap('lc8.npy','w+',np.uint8,(H,W))
    for y in range(0,H,2048):
        h=min(2048,H-y)
        o[y:y+h]=warp(sorted(glob.glob('src/dem_*' if kind=='demA' else 'src/lc_*')),E0,N1-y*res,W,h,res,Resampling.cubic if kind=='demA' else Resampling.nearest,np.float32 if kind=='demA' else np.uint8)[0]
    o.flush(); json.dump(dict(x0=E0,y1=N1,w=W,h=H,res=res),open(kind+'.json','w')); print(kind,W,H)
if kind=='s2':
    os.makedirs('s2',exist_ok=True); p,n=int(sys.argv[2]),int(sys.argv[3]); fs=sorted(glob.glob('src/s2_*'))
    for ix,iy in b[p::n]:
        f=f's2/{ix}_{iy}.npy'
        if os.path.exists(f): continue
        np.save(f,warp(fs,ix*2048,(iy+1)*2048,256,256,8,Resampling.bilinear,np.uint16,4))
    print('s2 done',p)
