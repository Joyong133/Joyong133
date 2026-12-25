import pyarrow.parquet as pq, numpy as np, shapely, pickle, json, time
from scipy.spatial import cKDTree
import scipy.ndimage as nd, scipy.sparse as sp
from scipy.sparse.linalg import splu
t0=time.time(); say=lambda *a: print(f'[{time.time()-t0:5.1f}]',*a,flush=True)
RT='busan gangneung gwangju daegu'.split()
rp=[]
for r in RT:
    d=pickle.load(open(f'route_{r}.pkl','rb')); p=np.vstack(d['poly']); q=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; t=np.arange(0,q[-1],40); rp.append(np.c_[np.interp(t,q,p[:,0]),np.interp(t,q,p[:,1])])
rtree=cKDTree(np.vstack(rp)); onroute=set()
for r in RT:
    d=pickle.load(open(f'route_{r}.pkl','rb')); onroute|={m[1] for m in d['meta']}
G=pickle.load(open('graph.pkl','rb')); XY,off,cls,sub=[G[k] for k in('XY','off','cls','sub')]; del G
say('loaded')
lim=dict(motorway=1800,trunk=1500,primary=1300,secondary=1100,tertiary=800,unclassified=520,residential=420,living_street=300,service=170)
dist,_=rtree.query(XY,distance_upper_bound=1801); dmin=np.minimum.reduceat(dist,off[:-1])
L=np.array([lim[c] for c in cls]); keep=dmin<L
sv=np.array([c=='service' and s in('driveway','alley') for c,s in zip(cls,sub)]); keep&=~sv
ids=np.nonzero(keep)[0]; say('segments',len(ids))
t=pq.read_table('roads.parquet',columns=['road_flags','level_rules','connectors','class','subclass']).take(ids)
fl=t['road_flags'].to_pylist(); lv=t['level_rules'].to_pylist(); cn=t['connectors'].to_pylist()
cid={}; X=[];Y=[]; FB=[];FT=[];LV=[];CL=[]; seg_v=[]; seg_s=[]
CI=dict(motorway=0,trunk=1,primary=2,secondary=3,tertiary=4,unclassified=5,residential=6,living_street=7,service=8)
nv=0
for k,i in enumerate(ids):
    p=XY[off[i]:off[i+1]]; s=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; ln=s[-1]
    if ln<0.5: seg_v.append(None);seg_s.append(None); continue
    c=sorted((q['at']*ln,q['connector_id']) for q in cn[k]); ca=np.array([a for a,_ in c])
    n=max(1,int(np.ceil(ln/16))); base=np.linspace(0,ln,n+1)
    if len(ca): base=base[np.min(np.abs(base[:,None]-ca[None]),axis=1)>4]
    q=np.r_[base,ca]; o=np.argsort(q,kind='stable'); q=q[o]; tag=np.r_[np.full(len(base),-1),np.arange(len(ca))][o]
    x=np.interp(q,s,p[:,0]); y=np.interp(q,s,p[:,1]); u=q/ln
    b=np.zeros(len(q),bool); tn=b.copy(); le=np.zeros(len(q),np.int8)
    for f in fl[k] or []:
        w=f.get('between') or [0,1]; m=(u>=w[0]-1e-9)&(u<=w[1]+1e-9)
        if 'is_bridge' in f['values']: b|=m
        if 'is_tunnel' in f['values']: tn|=m
    for f in lv[k] or []:
        w=f.get('between') or [0,1]; le[(u>=w[0]-1e-9)&(u<=w[1]+1e-9)]=f['value']
    idx=np.empty(len(q),int)
    for j in range(len(q)):
        key=c[tag[j]][1] if tag[j]>=0 else None; v=cid.get(key) if key else None
        if v is None:
            v=nv; nv+=1; X.append(x[j]);Y.append(y[j]); FB.append(b[j]);FT.append(tn[j]);CL.append(CI[cls[i]])
            if key: cid[key]=v
        else:
            FB[v]=FB[v] and b[j]; FT[v]=FT[v] and tn[j]; CL[v]=min(CL[v],CI[cls[i]])
        idx[j]=v
    seg_v.append(idx); seg_s.append((q,b,tn,le))
X=np.array(X);Y=np.array(Y);FB=np.array(FB);FT=np.array(FT);CL=np.array(CL); say('verts',nv)
m=json.load(open('demA.json')); g=np.load('gnd16.npy',mmap_mode='r')
cx=(X-m['x0'])/16-.5; cy=(m['y1']-Y)/16-.5
g2=nd.uniform_filter(np.asarray(g),3); Z=nd.map_coordinates(g2,[cy,cx],order=1,mode='nearest'); del g2; say('dem')
# --- system
rows=[];cols=[];vals=[];rhs=[];nr=0
def add(ix,co,r):  # ix,co (m,k)
    global nr
    m_,k=ix.shape; rows.append(np.repeat(np.arange(nr,nr+m_),k)); cols.append(ix.ravel()); vals.append(co.ravel()); rhs.append(np.broadcast_to(r,(m_,)).copy()); nr+=m_
sd=np.array([4.5,3,2.2,1.8,1.6,1.4,1.2,1.2,1.0]); sg=np.array([.0013,.0025,.004,.006,.008,.012,.014,.014,.016]); gl=np.array([.045,.05,.06,.07,.08,.1,.12,.12,.1])
wd=1/sd[CL]; wd[FB|FT]=0.01
add(np.arange(nv)[:,None],wd[:,None],wd*Z)
T3=[];T2=[]
ends={}
for k,i in enumerate(ids):
    v=seg_v[k]
    if v is None: continue
    q=seg_s[k][0]; c=CI[cls[i]]*(1) + (0 if sub[i]!='link' else 0); cl=min(8,c+(2 if sub[i]=='link' else 0))
    if len(v)>2: T3.append(np.c_[v[:-2],v[1:-1],v[2:],np.diff(q)[:-1],np.diff(q)[1:],np.full(len(v)-2,cl)])
    T2.append(np.c_[v[:-1],v[1:],np.diff(q),np.full(len(v)-1,cl)])
    if c<=4:
        ends.setdefault(v[0],[]).append((v[1],q[1]-q[0],cl)); ends.setdefault(v[-1],[]).append((v[-2],q[-1]-q[-2],cl))
for a,e in ends.items():     # smoothness across segment joints
    for x in range(len(e)):
        for y in range(x+1,len(e)):
            (p1,d1,c1),(p2,d2,c2)=e[x],e[y]
            u1=np.array([X[p1]-X[a],Y[p1]-Y[a]]); u2=np.array([X[p2]-X[a],Y[p2]-Y[a]])
            if u1@u2 < -.9*np.hypot(*u1)*np.hypot(*u2): T3.append(np.array([[p1,a,p2,max(d1,1),max(d2,1),max(c1,c2)]]))
T3=np.vstack(T3);T2=np.vstack(T2)
d1=np.maximum(T3[:,3],1.5);d2=np.maximum(T3[:,4],1.5);w=1/sg[T3[:,5].astype(int)]
add(T3[:,:3].astype(int),np.c_[w/d1,-w/d1-w/d2,w/d2],0.)
d=np.maximum(T2[:,2],1.5);w=.25/gl[T2[:,3].astype(int)]; w=np.where(FT[T2[:,0].astype(int)]|FT[T2[:,1].astype(int)],1.2/.02,w); add(T2[:,:2].astype(int),np.c_[-w/d,w/d],0.)
say('base rows',nr)
# --- grade-separated crossings
lines=[];lk=[]
for k,v in enumerate(seg_v):
    if v is not None and len(v)>1: lines.append(shapely.linestrings(np.c_[X[v],Y[v]])); lk.append(k)
lines=np.array(lines); lk=np.array(lk); st=shapely.STRtree(lines); a,b=st.query(lines,predicate='crosses'); mm=a<b; a,b=a[mm],b[mm]; say('cross cand',len(a))
C=[]
def at(k,s0):
    v=seg_v[k]; q,br,tn,le=seg_s[k]; j=min(max(np.searchsorted(q,s0)-1,0),len(q)-2); f=(s0-q[j])/max(q[j+1]-q[j],1e-6); jj=j if f<.5 else j+1
    return v[j],v[j+1],f,br[j]|br[j+1],tn[j]|tn[j+1],max(le[j],le[j+1]) if le[j]+le[j+1]>0 else min(le[j],le[j+1])
I=shapely.intersection(lines[a],lines[b])
for aa,bb,g_ in zip(a,b,I):
    ka,kb=lk[aa],lk[bb]
    for pt in shapely.get_parts(g_):
        if pt.geom_type!='Point': continue
        sa=shapely.line_locate_point(lines[aa],pt); sb=shapely.line_locate_point(lines[bb],pt)
        A=at(ka,sa);B=at(kb,sb)
        if len({A[0],A[1]}&{B[0],B[1]}): continue
        ca,cb=CI[cls[ids[ka]]],CI[cls[ids[kb]]]
        sA=A[5]*4+A[3]*2-A[4]*2; sB=B[5]*4+B[3]*2-B[4]*2
        if sA==sB: sA+= (cb-ca)*.1
        if sA==sB: continue
        u,l,cu,cl=(A,B,ca,cb) if sA>sB else (B,A,cb,ca)
        clr=7.2 if min(ca,cb)<=1 and cl<=4 else (6.2 if cl<=5 else 5.0)
        C.append((u[0],u[1],u[2],l[0],l[1],l[2],clr,cu,cl))
C=np.array(C); say('crossings',len(C))
A0=sp.csr_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(nr,nv)); r0=np.concatenate(rhs); N0=(A0.T@A0).tocsc(); R0=A0.T@r0
ci=C[:,[0,1,3,4]].astype(int); cc=np.c_[1-C[:,2],C[:,2],-(1-C[:,5]),-C[:,5]]
act=np.zeros(len(C),bool); h=None
for it in range(7):
    if h is not None:
        gap=(cc*h[ci]).sum(1); new=act&(gap<C[:,6]+.8)|(gap<C[:,6]-.15); ch=(new!=act).sum(); act=new
        say('iter',it,'active',act.sum(),'violated>1m',(gap<C[:,6]-1).sum(),'changed',ch)
        if ch<len(C)*.002: break
    w=2.2*act; B=sp.csr_matrix(((cc*w[:,None]).ravel(),(np.repeat(np.arange(len(C)),4),ci.ravel())),shape=(len(C),nv))
    lu=splu(N0+(B.T@B).tocsc(),permc_spec='MMD_AT_PLUS_A',options=dict(SymmetricMode=True),diag_pivot_thresh=0.); h=lu.solve(R0+B.T@(C[:,6]*w)); say('solved')
pickle.dump(dict(ids=ids,X=X,Y=Y,h=h,Z=Z,FB=FB,FT=FT,seg_v=seg_v,seg_s=seg_s,cls=[cls[i] for i in ids],sub=[sub[i] for i in ids],C=C),open('solved.pkl','wb')); say('done')
# route grade check
ix={int(i):k for k,i in enumerate(ids)}
for r in RT:
    d=pickle.load(open(f'route_{r}.pkl','rb')); S=[];Hh=[];Zz=[]
    for s,i,u,w,fw in d['meta']:
        k=ix[i]; v=seg_v[k]; q=seg_s[k][0]
        if v is None: continue
        ln=q[-1]; m_=(q>=u*ln-.01)&(q<=w*ln+.01); a=q[m_]-u*ln; hh=h[v[m_]];zz=Z[v[m_]]
        if not fw: a=(w-u)*ln-a[::-1]; hh=hh[::-1]; zz=zz[::-1]
        S+=list(s+a);Hh+=list(hh);Zz+=list(zz)
    S=np.array(S);Hh=np.array(Hh);tt=np.arange(0,S[-1],50);hh=np.interp(tt,S,Hh);gr=np.diff(hh)/50
    print(r,'h %.0f..%.0f'%(hh.min(),hh.max()),'grade p99 %.3f max %.3f'%(np.percentile(abs(gr),99),abs(gr).max()),'rms to dem %.1f'%np.sqrt(np.mean((np.array(Zz)-Hh)**2)))
