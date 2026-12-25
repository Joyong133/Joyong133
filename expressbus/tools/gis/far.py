import numpy as np,json,struct,scipy.ndimage as nd,zstandard,io
from PIL import Image
from multiprocessing import Pool
M=json.load(open('demA.json')); X0,Y1=M['x0'],M['y1']; D=np.load('dem128.npy'); DJ=json.load(open('dem128.json')); G=np.load('gnd16.npy',mmap_mode='r'); S=np.load('s2w.npy',mmap_mode='r'); SJ=json.load(open('s2w.json'))
BT=np.array(json.load(open('btiles.json')))
def grade(a):
    a=a.astype(np.float32)/10000; rgb=np.stack([a[...,0]-.010,a[...,1]-.013,a[...,2]-.019],-1).clip(.004,1); l=rgb.mean(-1,keepdims=True); rgb=(l+(rgb-l)*1.35).clip(.003,.5)*2; return (np.where(rgb<.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)*255).clip(0,255).astype(np.uint8)
def delta(a):
    a=a.astype(np.int32); b=a.copy(); b[:,1:]-=a[:,:-1]; c=b.copy(); c[1:]-=b[:-1]; o=c.astype(np.int16).ravel().view(np.uint8).reshape(-1,2); return o[:,0].tobytes()+o[:,1].tobytes()
def tile(a):
    lv,ix,iy=a; sz=8192 if lv=='c' else 32768; st=sz/64; x=ix*sz+np.arange(65)*st; y=iy*sz+np.arange(65)*st; yy,xx=np.meshgrid(y,x,indexing='ij')
    z=nd.map_coordinates(D,[(DJ['y1']-yy)/128-.5,(xx-DJ['x0'])/128-.5],order=1,mode='nearest')
    if lv=='d': z=nd.map_coordinates(nd.uniform_filter(D[max(0,int((DJ['y1']-iy*sz-sz)/128)-6):int((DJ['y1']-iy*sz)/128)+6,max(0,int((ix*sz-DJ['x0'])/128)-6):int((ix*sz+sz-DJ['x0'])/128)+6],3),[(DJ['y1']-yy)/128-.5-max(0,int((DJ['y1']-iy*sz-sz)/128)-6),(xx-DJ['x0'])/128-.5-max(0,int((ix*sz-DJ['x0'])/128)-6)],order=1,mode='nearest')
    n=256 if lv=='c' else 128; r=sz/n; f=int(r//32); r0=int((SJ['y1']-iy*sz-sz)//32); c0=int((ix*sz-SJ['x0'])//32); w=np.zeros((n*f,n*f,4),np.uint16)
    a0,b0,a1,b1=max(r0,0),max(c0,0),min(r0+n*f,SJ['h']),min(c0+n*f,SJ['w'])
    if a1>a0 and b1>b0: w[a0-r0:a1-r0,b0-c0:b1-c0]=S[a0:a1,b0:b1]
    if f>1: w=w.reshape(n,f,n,f,4).mean((1,3))
    im=grade(w); em=w[...,0]==0; im[em]=(38,62,84)
    b=io.BytesIO(); Image.fromarray(im).save(b,'WEBP',quality=76,method=6); b=b.getvalue(); raw=struct.pack('<Iii',0x3154434b,ix,iy)+delta(np.round(z*10)); zz=zstandard.ZstdCompressor(level=19).compress(raw)
    open(f'out/{lv}/{ix}_{iy}.bin','wb').write(struct.pack('<III',len(raw),len(zz),len(b))+zz+b); return len(zz)+len(b)
C=set();DD=set()
for ix,iy in BT:
    cx,cy=ix*2048+1024,iy*2048+1024
    for a in range(-2,3):
        for b in range(-2,3):
            if a*a+b*b<=5: C.add(('c',int((cx+a*5000)//8192),int((cy+b*5000)//8192)))
    for a in(-45000,0,45000):
        for b in(-45000,0,45000): DD.add(('d',int((cx+a)//32768),int((cy+b)//32768)))
if __name__=='__main__':
    with Pool(2) as p: r=list(p.imap_unordered(tile,sorted(C)+sorted(DD),chunksize=8))
    print('C',len(C),'D',len(DD),'MB',sum(r)/1e6)
