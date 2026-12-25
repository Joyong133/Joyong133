import pyarrow.parquet as pq, numpy as np, shapely, heapq, pickle, time, sys, json
from pyproj import Transformer
T=Transformer.from_crs(4326,5179,always_xy=True)
t0=time.time()
t=pq.read_table('roads.parquet')
cls=t['class'].to_pylist(); sub=t['subclass'].to_pylist(); acc=t['access_restrictions'].to_pylist(); con=t['connectors'].to_pylist(); rts=t['routes'].to_pylist()
G=shapely.from_wkb(np.array(t['geometry'].to_pylist(),dtype=object))
print('load',time.time()-t0)
SP=dict(motorway=100,trunk=65,primary=45,secondary=38,tertiary=30,unclassified=18,residential=12,living_street=8,service=9)
L=shapely.length(G)*95000 # approx deg->m scaled below
nid={}; adj=[]; pos=[]
def node(c,x,y):
    i=nid.get(c)
    if i is None:
        i=nid[c]=len(adj); adj.append([]); pos.append((x,y))
    return i
import math
edges=[]
co=shapely.get_coordinates(G); off=np.r_[0,np.cumsum(shapely.get_num_coordinates(G))]
X,Y=T.transform(co[:,0],co[:,1]); XY=np.c_[X,Y]
for i in range(len(cls)):
    p=XY[off[i]:off[i+1]]; d=np.hypot(*np.diff(p,axis=0).T); s=np.r_[0,np.cumsum(d)]; ln=s[-1]
    fw=bw=True
    for a in acc[i] or []:
        w=a.get('when') or {}
        if a['access_type']=='denied' and not a.get('between') and not w.get('mode') and not w.get('vehicle') and not w.get('during') and not w.get('using') and not w.get('recognized'):
            h=w.get('heading')
            if h=='backward': bw=False
            elif h=='forward': fw=False
            else:
                if cls[i]!='service': pass
    refs=frozenset(q['ref'] for q in (rts[i] or []) if q.get('network')=='KR:expressway')
    c=sorted(con[i],key=lambda q:q['at'])
    ns=[]
    for q in c:
        x=np.interp(q['at']*ln,s,p[:,0]); y=np.interp(q['at']*ln,s,p[:,1]); ns.append((node(q['connector_id'],x,y),q['at']))
    v=SP[cls[i]]*(0.62 if sub[i]=='link' else 1)*(0.4 if sub[i] in('parking_aisle','driveway','alley') else 1)
    for (a,u),(b,w) in zip(ns,ns[1:]):
        if a==b: continue
        e=len(edges); m=(w-u)*ln; edges.append((i,u,w,m/v*3.6,refs))
        if fw: adj[a].append((b,e,1))
        if bw: adj[b].append((a,e,0))
print('graph',len(adj),len(edges),time.time()-t0)
pos=np.array(pos)
pickle.dump(dict(adj=adj,edges=edges,pos=pos,XY=XY,off=off,cls=cls,sub=sub),open('graph.pkl','wb'))
