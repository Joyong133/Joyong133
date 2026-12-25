import rasterio,numpy as np,json,glob,sys
from rasterio.warp import reproject,Resampling,transform_bounds
from rasterio.transform import from_origin
m=json.load(open('demA.json')); M=16384*3; x0=m['x0']-M; y1=m['y1']+M; W=(m['w']*16+2*M)//32; H=(m['h']*16+2*M)//32
a=np.lib.format.open_memmap('s2w.npy','w+',np.uint16,(H,W,4)); json.dump(dict(x0=x0,y1=y1,w=W,h=H,res=32),open('s2w.json','w'))
from concurrent.futures import ProcessPoolExecutor
def one(f):
    with rasterio.open(f) as d:
        l,b,r,t=transform_bounds(d.crs,'EPSG:5179',*d.bounds); c0=max(0,int((l-x0)//32)); c1=min(W,int((r-x0)//32)+1); r0=max(0,int((y1-t)//32)); r1=min(H,int((y1-b)//32)+1)
        if c1<=c0 or r1<=r0: return
        ov=d.read(out_shape=(4,d.height//4,d.width//4),resampling=Resampling.average); tr=d.transform*d.transform.scale(4,4)
        o=np.zeros((4,r1-r0,c1-c0),np.uint16); reproject(ov,o,src_transform=tr,src_crs=d.crs,dst_transform=from_origin(x0+c0*32,y1-r0*32,32,32),dst_crs='EPSG:5179',resampling=Resampling.bilinear,src_nodata=0,dst_nodata=0,num_threads=1)
    b_=np.load('s2w.npy',mmap_mode='r+'); v=b_[r0:r1,c0:c1]; o=o.transpose(1,2,0); w=(v[...,0]==0)&(o[...,0]>0); v[w]=o[w]; b_.flush()
if __name__=='__main__':
    a.flush(); 
    with ProcessPoolExecutor(3) as ex: list(ex.map(one,sorted(glob.glob('src/s2_*'))))
    print('s2w done',W,H)
