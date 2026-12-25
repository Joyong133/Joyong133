import pickle, numpy as np, heapq, json, time, sys
from pyproj import Transformer
from scipy.spatial import cKDTree
T=Transformer.from_crs(4326,5179,always_xy=True); TI=Transformer.from_crs(5179,4326,always_xy=True)
D=pickle.load(open('graph.pkl','rb')); adj,edges,pos,XY,off,cls,sub=[D[k] for k in('adj','edges','pos','XY','off','cls','sub')]
print('loaded',flush=True)
def snap(lon,lat,k=60,ok=None,need=None):
    p=np.array(T.transform(lon,lat)); d,i=tr.query(p,k=k)
    return int(scc[i[0]]),d[0]
scc=np.nonzero(np.load('scc.npy'))[0]; tr=cKDTree(pos[scc])
def dij(s,g,allow,pen=6.0):
    gp=pos[g]; dist={s:0.}; prev={}; pq=[(0.,s)]; done=set()
    h=lambda n: np.hypot(pos[n,0]-gp[0],pos[n,1]-gp[1])/110*3.6
    while pq:
        f,u=heapq.heappop(pq)
        if u in done: continue
        done.add(u)
        if u==g: break
        du=dist[u]
        for v,e,fw in adj[u]:
            i,a,b,w,refs=edges[e]
            if cls[i]=='motorway' and refs and not (refs&allow): w*=pen
            if cls[i]=='trunk' : w*=1.25
            nd=du+w
            if nd<dist.get(v,1e18): dist[v]=nd; prev[v]=(u,e,fw); heapq.heappush(pq,(nd+h(v),v))
    path=[]; u=g
    while u!=s:
        pu,e,fw=prev[u]; path.append((e,fw)); u=pu
    return path[::-1],dist[g]
R=dict(
 busan=dict(allow={'1','50','45','301'},pts=[(127.00655,37.50535),(128.29667,36.34602),(129.09546,35.28474)]),
 daegu=dict(allow={'1','50','45'},pts=[(127.00655,37.50535),(128.25105,36.27461),(128.62983,35.87806)]),
 gwangju=dict(allow={'1','25'},pts=[(127.00387,37.50395),(127.11278,36.57059),(126.87979,35.16034)]),
 gangneung=dict(allow={'1','50','65'},pts=[(127.00655,37.50535),(128.13422,37.46366),(128.87981,37.75455)]))
which=sys.argv[1:] or list(R)
for k in which:
    r=R[k]; t0=time.time(); ns=[snap(*p) for p in r['pts']]
    segs=[];stops=[]
    for a,b in zip(ns,ns[1:]):
        p,c=dij(a[0],b[0],r['allow']); segs+=p; stops.append(len(segs))
    # polyline
    out=[];meta=[]; s=0; seq=[]
    for e,fw in segs:
        i,u,w,_,refs=edges[e]; p=XY[off[i]:off[i+1]]; d=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; ln=d[-1]
        a,b=u*ln,w*ln; m=(d>a+.01)&(d<b-.01); q=np.r_[[a],d[m],[b]]; q2=np.c_[np.interp(q,d,p[:,0]),np.interp(q,d,p[:,1])]
        if not fw: q2=q2[::-1]
        meta.append((s,i,u,w,fw)); s+=b-a; out.append(q2)
        key=cls[i]+('_link' if sub[i]=='link' else '')+':'+'/'.join(sorted(refs))
        if not seq or seq[-1][0]!=key: seq.append([key,0])
        seq[-1][1]+=(b-a)/1000
    stop_s=[meta[n][0] if n<len(meta) else s for n in stops]
    pickle.dump(dict(poly=out,meta=meta,stops=stop_s,length=s),open(f'route_{k}.pkl','wb'))
    print(k,'snap',[round(a[1]) for a in ns],'len %.1f km'%(s/1000),'stops',[round(x/1000,1) for x in stop_s],'t %.0fs'%(time.time()-t0))
    print('  ',[f'{a} {b:.1f}' for a,b in seq if b>0.8],flush=True)
