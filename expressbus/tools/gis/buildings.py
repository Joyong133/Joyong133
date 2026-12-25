# select + classify buildings near the routes
import pyarrow.parquet as pq,numpy as np,shapely,pickle,json,time
from pyproj import Transformer
from scipy.spatial import cKDTree
import scipy.ndimage as nd
t0=time.time(); T=Transformer.from_crs(4326,5179,always_xy=True)
rp=[]
for r in 'busan gangneung gwangju daegu'.split():
    d=pickle.load(open(f'route_{r}.pkl','rb')); p=np.vstack(d['poly']); q=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.arange(0,q[-1],50); rp.append(np.c_[np.interp(t,q,p[:,0]),np.interp(t,q,p[:,1])])
tr=cKDTree(np.vstack(rp))
t=pq.read_table('bld.parquet',columns=['bbox','class','subtype','height','num_floors','roof_shape'])
b=t['bbox'].combine_chunks(); cx=(b.field('xmin').to_numpy()+b.field('xmax').to_numpy())/2; cy=(b.field('ymin').to_numpy()+b.field('ymax').to_numpy())/2
x,y=T.transform(cx,cy); D,_=tr.query(np.c_[x,y],distance_upper_bound=3200); sel=np.nonzero(D<3000)[0]; print('near',len(sel),time.time()-t0)
t=t.take(sel); g=pq.read_table('bld.parquet',columns=['geometry']).take(sel)['geometry'].to_pylist(); G=shapely.from_wkb(np.array(g,dtype=object)); del g
def big(q): 
    return max(q.geoms,key=lambda a:a.area) if q.geom_type=='MultiPolygon' else q
G=np.array([shapely.Polygon(big(q).exterior) for q in G]); G=shapely.transform(G,lambda c:np.c_[T.transform(c[:,0],c[:,1])])
G=shapely.simplify(G,0.6); A=shapely.area(G); mr=shapely.minimum_rotated_rectangle(G); c=shapely.get_coordinates(shapely.get_exterior_ring(mr)).reshape(-1,5,2) if (shapely.get_num_coordinates(mr)==5).all() else None
if c is None:
    c=np.array([shapely.get_coordinates(m) if shapely.get_num_coordinates(m)==5 else np.zeros((5,2)) for m in mr])
e1=np.hypot(*(c[:,1]-c[:,0]).T); e2=np.hypot(*(c[:,2]-c[:,1]).T); lo=np.maximum(e1,e2); wi=np.minimum(e1,e2)
m=json.load(open('demA.json')); bh=np.load('bld_h16.npy',mmap_mode='r'); bh=nd.maximum_filter(np.asarray(bh),3); X,Y=x[sel],y[sel]; H16=bh[np.clip(((m['y1']-Y)/16).astype(int),0,m['h']-1),np.clip(((X-m['x0'])/16).astype(int),0,m['w']-1)]; del bh
lc=np.load('lc8.npy',mmap_mode='r'); bf=nd.uniform_filter((lc[::4,::4]==50).astype(np.float32),9); U=bf[np.clip(((m['y1']-Y)/32).astype(int),0,bf.shape[0]-1),np.clip(((X-m['x0'])/32).astype(int),0,bf.shape[1]-1)]
cl=np.array([k or '' for k in t['class'].to_pylist()]); ht=np.array([np.nan if v is None else v for v in t['height'].to_pylist()]); nf=np.array([np.nan if v is None else v for v in t['num_floors'].to_pylist()])
rng=np.random.default_rng(7); rn=rng.random(len(A)); ty=np.full(len(A),9,np.uint8); fl=np.ones(len(A))
slab=(wi>8)&(wi<22)&(lo/np.maximum(wi,1)>2.2)&(lo>28)&(A/np.maximum(lo*wi,1)>.5)
none=~np.isin(cl,['apartments','house','detached','commercial','industrial','greenhouse','school','roof','retail','university','office','warehouse','residential','hospital','factory'])
apt=(cl=='apartments')&(A>150)|(np.isin(cl,['residential',''])&(H16>14)&(A>220)&((U>.45)|slab)&(wi<40))
ty[(A<190)&(U<.55)]=1; ty[(A<190)&(U>=.55)]=2; ty[(A>=190)&(A<900)&(U>=.5)]=4; ty[(A>=190)&(U<.5)]=5; ty[(A>=900)]=5
ty[np.isin(cl,['house','detached'])]=1; ty[(cl=='house')&(U>.7)]=2; ty[np.isin(cl,['commercial','retail'])]=4; ty[np.isin(cl,['office','hospital'])]=3; ty[(cl=='commercial')&(H16>18)]=3
ty[np.isin(cl,['industrial','warehouse','factory'])]=5; ty[np.isin(cl,['school','university'])]=6; ty[apt]=0; ty[cl=='greenhouse']=7; ty[cl=='roof']=8
est=np.clip(H16*1.4,0,110)
fl=np.where(ty==0,np.clip(np.round(np.where(est>12,est/2.8,10+rn*10)),5,35),fl); fl=np.where(ty==1,1+(rn>.75),fl); fl=np.where(ty==2,2+np.floor(rn*3.2),fl); fl=np.where(ty==3,np.clip(np.round(est/3.6),4,30),fl)
fl=np.where(ty==4,np.clip(np.round(np.maximum(est/3.4,2+rn*3)),2,14),fl); fl=np.where(ty==5,1+(rn>.7)*(A<900),fl); fl=np.where(ty==6,np.clip(np.round(3+rn*2),3,5),fl)
fl=np.where(np.isfinite(nf)&(nf>0),nf,fl); st=np.select([ty==0,ty==1,ty==2,ty==3,ty==4,ty==5,ty==6,ty==7,ty==8],[2.8,3.0,2.9,3.7,3.5,6.0,3.6,3.0,5.5],3.2)
hh=np.where(np.isfinite(ht)&(ht>2),ht,fl*st+np.where(ty==0,1.2,.6)); hh=np.clip(hh,2.6,330)
ok=(A>14)&((D[sel]<1900)|((hh>32)))&(shapely.get_num_coordinates(G)>=4); print('kept',ok.sum(),np.bincount(ty[ok]),time.time()-t0)
pickle.dump(dict(G=G[ok],ty=ty[ok],h=hh[ok].astype(np.float32),fl=fl[ok],X=X[ok],Y=Y[ok],D=D[sel][ok]),open('bsel.pkl','wb')); print('avg pts',shapely.get_num_coordinates(G[ok]).mean(),time.time()-t0)
