import numpy as np,pickle,json,time,struct,shapely,zstandard,io,sys,os,pyarrow.parquet as pq
from PIL import Image,ImageDraw
from scipy.spatial import cKDTree
import scipy.ndimage as nd
from pyproj import Transformer
from multiprocessing import Pool
t0=time.time(); say=lambda *a: print(f'[{time.time()-t0:5.1f}]',*a,flush=True)
RT='busan gangneung gwangju daegu'.split(); BT=[tuple(b) for b in json.load(open('btiles.json'))]; M=json.load(open('demA.json')); X0,Y1=M['x0'],M['y1']
P=pickle.load(open('solved.pkl','rb')); VX,VY,VH=P['X'],P['Y'],P['h']; OW=np.load('oneway.npy'); CLS=P['cls']; SUB=P['sub']
CI=dict(motorway=0,trunk=1,primary=2,secondary=3,tertiary=4,unclassified=5,residential=6,living_street=7,service=8)
R={r:pickle.load(open(f'rt_{r}.pkl','rb')) for r in RT}
# carve points -------------------------------------------------
cp=[];rl=[]
for bi,r in enumerate(RT):
    a=R[r]['arr']; hd=np.arctan2(np.gradient(a['y']),np.gradient(a['x'])); nx,ny=np.sin(hd),-np.cos(hd) # right normal
    hw=a['nl']*a['lw']/2+np.where(a['mw'],2.6,1.2); kind=np.where(a['tun'],2,np.where(a['br'],1,0)); ph=np.full(len(hd),99)
    t=a['tun'].astype(int); d=np.diff(np.r_[0,t,0]); 
    for s,e in zip(np.nonzero(d==1)[0],np.nonzero(d==-1)[0]): n=e-s; ph[s:e]=np.minimum(np.arange(n),np.arange(n)[::-1])
    def push(off,dh,w): cp.append(np.c_[a['x']+nx*off,a['y']+ny*off,a['h']+dh,w,kind,ph])
    push(a['own'],0,hw); m=a['typ']>0; q=np.c_[a['x']+nx*a['opp'],a['y']+ny*a['opp'],a['h']+a['oh'],hw,kind,ph][m]; cp.append(q)
    m2=(a['typ']==2)&(~a['tun'])&(abs(a['opp'])<30); mid=np.c_[a['x']+nx*a['opp']/2,a['y']+ny*a['opp']/2,a['h']+a['oh']/2,np.maximum(1,abs(a['opp'])/2-hw+1),kind,ph][m2]; cp.append(mid)
    own=np.c_[a['x'],a['y']]; opp=np.c_[a['x']+nx*a['opp'],a['y']+ny*a['opp']]; rl.append((cKDTree(own),cKDTree(opp[a['typ']==2]) if (a['typ']==2).any() else None,a['h'],(a['h']+a['oh'])[a['typ']==2],hd,hd[a['typ']==2]+np.pi))
# road pieces --------------------------------------------------
HW=[7.2,7.0,6.6,5.2,3.6,2.8,2.6,2.4,2.3]; pieces=[]
for k,v in enumerate(P['seg_v']):
    if v is None or len(v)<2: continue
    q,br,tn,le=P['seg_s'][k]; c=CI[CLS[k]]; lk=SUB[k]=='link'; ow=bool(OW[k]); hw=2.6 if lk else (HW[c]*(.6 if ow and c in(1,2,3,4) else 1))
    lanes=(1 if lk else [2,2,2,2,1,1,1,1,1][c]); st=0
    while st<len(v)-1:
        e=min(len(v)-1,np.searchsorted(q,q[st]+260)); e=max(e,st+1)
        if len(v)-1-e<3: e=len(v)-1
        pieces.append((c,int(ow)|int(lk)<<1,lanes,v[st:e+1],br[st:e+1]|0,tn[st:e+1]|0,hw)); st=e
say('pieces',len(pieces)); mask=np.zeros(len(pieces),np.uint8)
mx=np.array([VX[p[3]].mean() for p in pieces]); my=np.array([VY[p[3]].mean() for p in pieces])
for i,p in enumerate(pieces):
    x,y,h=VX[p[3]],VY[p[3]],VH[p[3]]; an=np.arctan2(np.gradient(y),np.gradient(x))
    if p[0]>3 and not p[1]&2 and p[0]!=8 and p[0]>5: pass
    for bi,(A,B,ha,hb,da,db) in enumerate(rl):
        for T_,hh,dd in((A,ha,da),(B,hb,db)):
            if T_ is None: continue
            d,j=T_.query(np.c_[x,y],distance_upper_bound=5.); g=(d<5); 
            if g.mean()<.6: continue
            j=np.minimum(j,len(hh)-1); g&=(abs(hh[j]-h)<2)&(abs(np.cos(dd[j]-an))>.94)
            if g.mean()>=.75: mask[i]|=1<<bi
say('covered',[(mask>>b&1).sum() for b in range(4)])
for i,p in enumerate(pieces):
    if mask[i]: continue
    x,y,h=VX[p[3]],VY[p[3]],VH[p[3]]; s=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]; t=np.linspace(0,s[-1],max(2,int(s[-1]/5)+1)); j=np.clip(np.searchsorted(s,t),0,len(s)-1)
    cp.append(np.c_[np.interp(t,s,x),np.interp(t,s,y),np.interp(t,s,h),np.full(len(t),p[6]),np.where(p[5][j],2,np.where(p[4][j],1,0)),np.full(len(t),99)])
cp=np.vstack(cp); say('carve pts',len(cp)); ct=cKDTree(cp[:,:2])
rt=cKDTree(np.vstack([np.c_[R[r]['arr']['x'],R[r]['arr']['y']][::4] for r in RT]))
GND=np.load('gnd16.npy',mmap_mode='r'); LC=np.load('lc8.npy',mmap_mode='r')
B=pickle.load(open('bsel.pkl','rb')); 
w=ct.query(np.c_[B['X'],B['Y']])[0]; okb=np.ones(len(B['X']),bool); dd,jj=ct.query(np.c_[B['X'],B['Y']]); okb&=~((dd<cp[jj,3]*.8)&(cp[jj,4]!=2)); say('bld on road removed',(~okb).sum())
from collections import defaultdict
bb=defaultdict(list)
for i in np.nonzero(okb)[0]: bb[(int(B['X'][i]//2048),int(B['Y'][i]//2048))].append(i)
pb=defaultdict(list)
for i in range(len(pieces)): pb[(int(mx[i]//2048),int(my[i]//2048))].append(i)
T=Transformer.from_crs(4326,5179,always_xy=True)
inf=pq.read_table('infra.parquet',columns=['class','geometry']); ic=np.array(inf['class'].to_pylist()); pl=shapely.from_wkb(np.array(inf.take(np.nonzero(ic=='power_line')[0])['geometry'].to_pylist(),dtype=object)); spans=defaultdict(list)
for g in pl:
    c=shapely.get_coordinates(g); 
    if len(c)<2: continue
    x,y=T.transform(c[:,0],c[:,1]); d,_=rt.query(np.c_[x,y],distance_upper_bound=2300)
    for a in range(len(x)-1):
        if d[a]<2300 and 30<np.hypot(x[a+1]-x[a],y[a+1]-y[a])<900: spans[(int(x[a]//2048),int(y[a]//2048))].append((x[a],y[a],x[a+1],y[a+1]))
say('spans',sum(map(len,spans.values())))
lp=pq.read_table('infra.parquet',columns=['class','geometry']).take(np.nonzero(ic=='parking')[0]); PK=shapely.from_wkb(np.array(lp['geometry'].to_pylist(),dtype=object)); PK=np.array([max(g.geoms,key=lambda a:a.area) if g.geom_type=='MultiPolygon' else g for g in PK if g.geom_type in('Polygon','MultiPolygon')]); PK=shapely.transform(PK,lambda c:np.c_[T.transform(c[:,0],c[:,1])]); pc=shapely.centroid(PK); pd_=rt.query(np.c_[shapely.get_x(pc),shapely.get_y(pc)],distance_upper_bound=1200)[0]; PK=[(g,d) for g,d in zip(PK,pd_) if d<1200 and g.area>250]; parks=defaultdict(list)
for g,d in PK: c=g.centroid; parks[(int(c.x//2048),int(c.y//2048))].append((g,d))
cars=defaultdict(list); rngc=np.random.default_rng(3); bST=shapely.STRtree(B['G'])
for g,d in PK:
    if d>330 or g.area<500: continue
    mrr=shapely.get_coordinates(shapely.minimum_rotated_rectangle(g)); e1=mrr[1]-mrr[0]; e2=mrr[2]-mrr[1]; u=e1 if np.hypot(*e1)>np.hypot(*e2) else e2; u=u/np.hypot(*u); n=np.array([-u[1],u[0]]); c0=np.array([g.centroid.x,g.centroid.y]); q=shapely.get_coordinates(g)-c0; a0,a1=(q@u).min(),(q@u).max(); b0,b1=(q@n).min(),(q@n).max(); row=0; bb_=b0+3.0; C_=[]
    while bb_<b1-2.5:
        a_=np.arange(a0+1.6,a1-1.4,2.6); a_=a_[rngc.random(len(a_))<.62]; C_.append(np.c_[c0+np.outer(a_,u)+n*bb_,np.full(len(a_),row%2)]); bb_+=5.2 if row%2==0 else 11.2; row+=1
    if not C_: continue
    C_=np.vstack(C_); inn=shapely.contains_xy(g.buffer(-2.2),C_[:,0],C_[:,1]); C_=C_[inn]; dr_,jr_=ct.query(C_[:,:2]) if len(C_) else (np.zeros(0),np.zeros(0,int)); C_=C_[dr_>cp[jr_,3]+2.2] if len(C_) else C_
    for x_,y_,f_ in C_[:400]: cars[(int(x_//2048),int(y_//2048))].append((x_,y_,np.arctan2(n[1],n[0])+(np.pi if f_ else 0)))
say('parking',len(PK),'cars',sum(map(len,cars.values())))
def gsample(x,y): return nd.map_coordinates(GND[:],[(Y1-y)/16-.5,(x-X0)/16-.5],order=1,mode='nearest')
LM=np.zeros(256,np.uint8); LM[[10,20,30,40,50,60,70,80,90,95,100]]=[1,2,3,4,5,6,6,7,8,1,3]
def gwin(ix,iy,step,n):
    x=ix*2048+np.arange(n)*step; y=iy*2048+np.arange(n)*step; c0=int((x[0]-X0)//16)-3; r0=int((Y1-y[-1])//16)-3; sz=int(n*step//16)+8; W=np.asarray(GND[max(r0,0):r0+sz,max(c0,0):c0+sz])
    yy,xx=np.meshgrid(y,x,indexing='ij'); return x,y,nd.map_coordinates(W,[(Y1-yy)/16-.5-max(r0,0),(xx-X0)/16-.5-max(c0,0)],order=1,mode='nearest')
def carve(xx,yy,z):
    pts=np.c_[xx.ravel(),yy.ravel()]; z=z.ravel().copy(); near=np.nonzero(ct.query(pts,distance_upper_bound=75)[0]<75)[0]; hole=np.zeros(len(z),bool)
    if len(near)==0: return z.reshape(xx.shape)
    d,j=ct.query(pts[near],k=28,distance_upper_bound=75); ok=d<75; j=np.where(ok,j,0); c=cp[j]; e=np.where(ok,d-c[...,3],1e6); h=c[...,2]-.35; k=c[...,4]; zz=z[near]
    gr=ok&(k==0); lo=np.where(gr,h-np.maximum(e-1,0)/1.6,-1e9).max(1); hi=np.where(gr,h+np.maximum(e-1,0)/1.15,1e9).min(1)
    bh=np.where(ok&(k==1)&(e<2.5),h-2.0,1e9).min(1); tl=np.where(ok&(k==2)&(e<4)&(c[...,5]>3),h+10.5,-1e9).max(1)
    zz=np.minimum(np.maximum(zz,np.minimum(lo,1e8)),hi); fe=np.where(gr,e,1e6); m=fe.argmin(1); r=np.arange(len(m)); fl=fe[r,m]<=1.0; zz=np.where(fl,h[r,m],zz); zz=np.minimum(zz,bh); zz=np.maximum(zz,np.where(fl,-1e9,tl)); z[near]=zz
    return z.reshape(xx.shape)
def delta(a):
    a=a.astype(np.int32); b=a.copy(); b[:,1:]-=a[:,:-1]; c=b.copy(); c[1:]-=b[:-1]; o=c.astype(np.int16).ravel().view(np.uint8).reshape(-1,2); return o[:,0].tobytes()+o[:,1].tobytes()
ZC=lambda b: zstandard.ZstdCompressor(level=19).compress(b)
def grade(a): # (4,h,w) reflectance*1e4 -> sRGB of albedo*2
    a=a.astype(np.float32)/10000; rgb=np.stack([a[0]-.010,a[1]-.013,a[2]-.019],-1).clip(.004,1); l=rgb.mean(-1,keepdims=True); rgb=(l+(rgb-l)*1.35).clip(.003,.5)*2; return (np.where(rgb<.0031308,rgb*12.92,1.055*rgb**(1/2.4)-.055)*255).clip(0,255).astype(np.uint8)
def webp(im,q): b=io.BytesIO(); Image.fromarray(im).save(b,'WEBP',quality=q,method=6); return b.getvalue()
def btile(t):
    ix,iy=t; ox,oy=ix*2048,iy*2048; out=[]; x,y,z=gwin(ix,iy,32,65); xx,yy=np.meshgrid(x,y); z=carve(xx,yy,z)
    # A tiles
    A=[];am=0; x8=ox+np.arange(257)*8.; y8=oy+np.arange(257)*8.
    dA=rt.query(np.c_[[ (ox+i*512+256,oy+j*512+256) for j in range(4) for i in range(4)]],distance_upper_bound=720)[0]
    if (dA<660).any():
        _,_,z8=gwin(ix,iy,8,257); X8,Y8=np.meshgrid(x8,y8); z8=carve(X8,Y8,z8); full=z8
        for a in range(16):
            if dA[a]<660: am|=1<<a
        # keep 32 m grid identical where A exists
        zz=z8[::4,::4]; z=zz
    out.append(struct.pack('<IiiH',0x3154424b,ix,iy,am)); out.append(delta(np.round(z*10)))
    c0=(ox-X0)//8; r0=(Y1-oy-2048)//8; lc=LM[np.asarray(LC[r0:r0+256,c0:c0+256])][::-1].copy()
    im=Image.new('L',(256,256),0); dr=ImageDraw.Draw(im)
    for dx in(-1,0,1):
        for dy in(-1,0,1):
            for i in pb.get((ix+dx,iy+dy),()):
                p=pieces[i]
                if p[5].all(): continue
                q=[((a-ox)/8,(b-oy)/8) for a,b in zip(VX[p[3]],VY[p[3]])]; dr.line(q,fill=255,width=max(1,int(round((p[6]*2+5)/8))))
            for g_,_ in parks.get((ix+dx,iy+dy),()): dr.polygon([((a-ox)/8,(b-oy)/8) for a,b in shapely.get_coordinates(shapely.get_exterior_ring(g_))],fill=64)
            for i in bb.get((ix+dx,iy+dy),()):
                q=[((a-ox)/8,(b-oy)/8) for a,b in shapely.get_coordinates(B['G'][i])]; dr.polygon(q,fill=128,outline=128)
    j=np.nonzero(rt.query([[ox+1024,oy+1024]],distance_upper_bound=2600)[0]<2600)[0]
    if len(j):
        s=cp[:0]
        q=ct.query_ball_point([ox+1024,oy+1024],1500); s=cp[q]; s=s[(s[:,4]!=2)&(s[:,3]>4)]
        for a,b,_,w_,_,_ in s: dr.ellipse([(a-ox-w_-3.5)/8,(b-oy-w_-3.5)/8,(a-ox+w_+3.5)/8,(b-oy+w_+3.5)/8],fill=255)
    rd=np.asarray(im); q_=(rd>0)&(lc!=7); lc[q_]=np.select([rd[q_]==128,rd[q_]==64],[5,10],9)
    fl=lc.ravel(); out.append((fl[::2]|fl[1::2]<<4).astype(np.uint8).tobytes())
    s2=np.load(f's2/{ix}_{iy}.npy').astype(np.float32); s2=s2[:,::-1]; l=s2[:3].mean(0); gy,gx=np.gradient(nd.gaussian_filter(l,1)); ori=np.zeros((8,8),np.uint8)
    J=[np.add.reduceat(np.add.reduceat(q_,np.arange(0,256,32),0),np.arange(0,256,32),1) for q_ in(gx*gx-gy*gy,2*gx*gy)]; ori=(((np.arctan2(J[1],J[0])/2)%np.pi)/np.pi*255).astype(np.uint8); out.append(ori.tobytes())
    if am:
        for a in range(16):
            if am>>a&1:
                i,j=a%4,a//4; q=full[j*64:j*64+65,i*64:i*64+65]; b0=int(np.floor(q.mean())); out.append(struct.pack('<h',b0)); out.append(delta(np.clip(np.round((q-b0)*50),-32700,32700)))
                cx=ox+i*512+np.arange(64)*8+4.; cy=oy+j*512+np.arange(64)*8+4.; gx_,gy_=np.meshgrid(cx,cy); d,jx=ct.query(np.c_[gx_.ravel(),gy_.ravel()],k=6,distance_upper_bound=26); jj=np.where(d<26,jx,0); c=cp[jj]
                ho=((d<26)&(c[...,4]==2)&(c[...,5]<5)&(d<c[...,3]+2.5)).any(1); ho=np.nonzero(ho)[0].astype(np.uint16); out.append(struct.pack('<H',len(ho))+ho.tobytes())
    pcs=pb.get(t,[]); out.append(struct.pack('<I',len(pcs)))
    for i in pcs:
        c,fg,la,v,br,tn,hw=pieces[i]; q=np.c_[np.round((VX[v]-ox)*8),np.round((VY[v]-oy)*8),np.round(VH[v]*20)].clip(-32700,32700).astype('<i2'); out.append(struct.pack('<BBBBHB',c,fg,la,int(mask[i]),len(v),int(hw*10))+q.tobytes()+(br.astype(np.uint8)|tn.astype(np.uint8)<<1).tobytes())
    bl=bb.get(t,[]); out.append(struct.pack('<I',len(bl))); 
    if bl:
        gz=gsample_tile(np.array([B['X'][i] for i in bl]),np.array([B['Y'][i] for i in bl]),ix,iy,z)
        for i,zb in zip(bl,gz):
            c=shapely.get_coordinates(shapely.orient_polygons(B['G'][i]))[:-1][:24]; q=np.round((c-[ox,oy])*8).clip(-32700,32700).astype('<i2'); out.append(struct.pack('<BBhHB',int(B['ty'][i]),i*37%251,int(round(zb*10)),int(B['h'][i]*10),len(c))+q.tobytes())
    sp=spans.get(t,[]); out.append(struct.pack('<I',len(sp)))
    for a,b,c,d in sp:
        w=lambda u,v_: float(np.asarray(GND[int(np.clip((Y1-v_)/16,0,GND.shape[0]-1)),int(np.clip((u-X0)/16,0,GND.shape[1]-1))])); out.append(struct.pack('<hhhhhh',*[int(np.clip(q_,-32700,32700)) for q_ in((a-ox)*4,(b-oy)*4,w(a,b)*10,(c-ox)*4,(d-oy)*4,w(c,d)*10)]))
    r_,b_=s2[0],s2[2]; gh=((lc==4)|(lc==6))&(l>1050)&(b_/np.maximum(r_,1)>.80)&(s2[3]/np.maximum(r_,1)<2.6); g4=gh.reshape(64,4,64,4).mean((1,3))>.55; yy_,xx_=np.nonzero(g4); out.append(struct.pack('<I',len(xx_))+np.c_[xx_,yy_].astype(np.uint8).tobytes())
    cr=cars.get(t,[]); out.append(struct.pack('<I',len(cr)))
    if cr:
        cz=gsample_tile(np.array([c[0] for c in cr]),np.array([c[1] for c in cr]),ix,iy,z)
        for (a,b,g_),h_ in zip(cr,cz): out.append(struct.pack('<hhhBB',int((a-ox)*8),int((b-oy)*8),int(round(h_*10)),int((g_%(2*np.pi))/(2*np.pi)*255),int(a*7)%251))
    raw=b''.join(out); z_=ZC(raw); im=webp(grade(s2),76); open(f'out/b/{ix}_{iy}.bin','wb').write(struct.pack('<III',len(raw),len(z_),len(im))+z_+im); return len(raw),len(z_),len(im),len(bl),len(pcs),len(xx_)
def gsample_tile(x,y,ix,iy,z): return nd.map_coordinates(z,[(y-iy*2048)/32,(x-ix*2048)/32],order=1,mode='nearest')
if __name__=='__main__':
    say('start tiles',len(BT)); jobs=BT if len(sys.argv)<2 else BT[::int(sys.argv[1])]
    with Pool(4) as p: r=np.array(list(p.imap_unordered(btile,jobs,chunksize=8)))
    say('raw %.1fMB zstd %.1fMB webp %.1fMB bld %d pieces %d gh %d'%(r[:,0].sum()/1e6,r[:,1].sum()/1e6,r[:,2].sum()/1e6,r[:,3].sum(),r[:,4].sum(),r[:,5].sum()))
