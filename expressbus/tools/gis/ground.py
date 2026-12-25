# DSM -> approximate bare-earth terrain (remove canopy and buildings), 16 m
import numpy as np, scipy.ndimage as nd, json, time
t=time.time(); d=np.load('dem16.npy'); l=np.load('lc8.npy',mmap_mode='r')
H,W=d.shape
def frac(c): 
    m=(l[:H*2,:W*2]==c); return (m[::2,::2].astype(np.float32)+m[1::2,::2]+m[::2,1::2]+m[1::2,1::2])/4
tree=nd.uniform_filter(frac(10),3); built=nd.uniform_filter(frac(50),5)
mn=nd.minimum_filter(d,5); op=nd.uniform_filter(nd.maximum_filter(mn,3),5)
g=d-6.0*tree; w=np.clip(built*1.6,0,1); g=g*(1-w)+np.minimum(g,op+1.0)*w
np.save('gnd16.npy',g.astype(np.float32)); np.save('bld_h16.npy',np.clip(d-op,0,90).astype(np.float32)); print('ground',time.time()-t)
