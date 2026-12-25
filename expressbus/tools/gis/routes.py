import pickle,numpy as np,json,time,shapely,pyarrow.parquet as pq,scipy.ndimage as nd,re,sys
from scipy.spatial import cKDTree
from pyproj import Transformer
t0=time.time(); T=Transformer.from_crs(4326,5179,always_xy=True)
P=pickle.load(open('solved.pkl','rb')); ids=P['ids']; ix={int(i):k for k,i in enumerate(ids)}; VX,VY,VH,FB,FT=P['X'],P['Y'],P['h'],P['FB'],P['FT']
tab=pq.read_table('roads.parquet',columns=['class','subclass','access_restrictions','speed_limits','routes','destinations','names','connectors']).take(ids); acc=tab['access_restrictions'].to_pylist(); spd=tab['speed_limits'].to_pylist(); rts=tab['routes'].to_pylist(); dst=tab['destinations'].to_pylist(); con=tab['connectors'].to_pylist()
def oneway(k):
    return any(a['access_type']=='denied' and (a.get('when') or {}).get('heading') and not a.get('between') and not (a['when'].get('mode')) for a in acc[k] or [])
OW=np.array([oneway(k) for k in range(len(ids))]); cls=np.array(P['cls']); sub=np.array([s or '' for s in P['sub']])
np.save('oneway.npy',OW)
inf=pq.read_table('infra.parquet',columns=['class','names','geometry']); ic=np.array(inf['class'].to_pylist()); 
def pts(c):
    j=np.nonzero(ic==c)[0]; q=inf.take(j); g=shapely.centroid(shapely.from_wkb(np.array(q['geometry'].to_pylist(),dtype=object))); return np.c_[T.transform(shapely.get_x(g),shapely.get_y(g))],[ (n or {}).get('primary') for n in q['names'].to_pylist()]
J,Jn=pts('motorway_junction'); TB,_=pts('toll_booth'); SG,_=pts('traffic_signals')
B=pickle.load(open('bsel.pkl','rb')); bt=cKDTree(np.c_[B['X'],B['Y']])
SCH=dict(busan=(259,'부산','부산종합버스터미널','낙동강의성휴게소'),gangneung=(167,'강릉','강릉고속버스터미널','횡성휴게소'),gwangju=(221,'광주','광주 유·스퀘어','정안알밤휴게소'),daegu=(227,'대구','동대구터미널','선산휴게소'))
TUN=dict(gangneung=[(34.5,'마성터널'),(45,'양지터널'),(156,'둔내터널'),(165,'봉평터널'),(180.5,'진부1터널'),(202,'대관령1터널')],busan=[(34.5,'마성터널'),(45,'양지터널'),(139,'문경새재터널')],daegu=[(34.5,'마성터널'),(45,'양지터널'),(139,'문경새재터널')],gwangju=[(103.5,'차령터널'),(250.5,'호남터널')])
def runs(m):
    d=np.diff(np.r_[0,m.astype(int),0]); return list(zip(np.nonzero(d==1)[0],np.nonzero(d==-1)[0]))
def clean(m,gap,mn):
    m=m.copy()
    for a,b in runs(~m):
        if b-a<gap and a>0 and b<len(m): m[a:b]=True
    for a,b in runs(m):
        if b-a<mn: m[a:b]=False
    return m
DS=4.0
def lanes(ref,km,x,y,c,lk,route):
    if lk: return 1 if c!='x' else 2
    if c=='motorway':
        if '1' in ref: return 5 if km<20 else (4 if km<200 else 3)
        if '50' in ref: return 4 if km<45 else (3 if km<78 else 2)
        if '25' in ref: return 3 if 137<km<185 else 2
        return 2
    return dict(trunk=4,primary=3,secondary=2,tertiary=1).get(c,1)
meta_out={}
for r in (sys.argv[1:] or SCH):
    d=pickle.load(open(f'route_{r}.pkl','rb')); S=[];V=[];K=[]
    for s,i,u,w,fw in d['meta']:
        k=ix[i]; v=P['seg_v'][k]
        if v is None: continue
        q=P['seg_s'][k][0]; ln=q[-1]; m=(q>=u*ln-.01)&(q<=w*ln+.01); a=q[m]-u*ln; vv=v[m]
        if not fw: a=(w-u)*ln-a[::-1]; vv=vv[::-1]
        S+=list(s+a);V+=list(vv);K+=[k]*len(vv)
    S=np.array(S);V=np.array(V);K=np.array(K); keep=np.r_[True,np.diff(S)>.05]; S,V,K=S[keep],V[keep],K[keep]
    s=np.arange(0,S[-1],2.0); x=np.interp(s,S,VX[V]);y=np.interp(s,S,VY[V]);h=np.interp(s,S,VH[V]); kk=K[np.clip(np.searchsorted(S,s,side='right')-1,0,len(K)-1)]
    c=cls[kk]; lk=sub[kk]=='link'; mw=(c=='motorway')&~lk; tk=np.isin(c,['trunk','motorway'])
    wt=nd.gaussian_filter1d(mw.astype(float),30); wl=nd.gaussian_filter1d((tk&~mw).astype(float),10)
    def sm(a):
        f=nd.gaussian_filter1d; pad=lambda s_: f(a,s_/2.,mode='nearest'); hi,mi,lo=pad(28),pad(10),pad(4.5); w1=np.clip(wt,0,1); w2=np.clip(wl,0,1)*(1-w1); return hi*w1+mi*w2+lo*(1-w1-w2)
    e=np.array([x[0],y[0],x[-1],y[-1]]); xs,ys=sm(x),sm(y); hs=nd.gaussian_filter1d(h,18,mode='nearest')
    q=np.r_[0,np.cumsum(np.hypot(np.diff(xs),np.diff(ys)))]; L=q[-1]; n=int(L//DS); g=np.arange(n+1)*DS
    f=lambda a: np.interp(g,q,a)
    X,Y,H=f(xs),f(ys),f(hs); idx=np.clip(np.searchsorted(q,g),0,len(q)-1); kk=kk[idx]; c=cls[kk]; lk=sub[kk]=='link'; mw=(c=='motorway')&~lk
    hd=np.unwrap(np.arctan2(np.gradient(Y),np.gradient(X))); cur=nd.gaussian_filter1d(np.gradient(hd,DS),3)
    vi=np.clip(np.searchsorted(S,np.interp(g,q,s)),0,len(V)-1); tun=clean(FT[V[vi]],8,12); br=clean(FB[V[vi]]&~tun,6,5)&~tun
    ref=[ '/'.join(sorted({z['ref'] for z in rts[k] or [] if z['network']=='KR:expressway'})) for k in kk]; km=g/1000
    nl=np.array([lanes(set(a.split('/')),b_,0,0,c_,l_,r) for a,b_,c_,l_ in zip(ref,km,c,lk)]); ow=OW[kk]
    # opposite carriageway
    cand=np.nonzero(np.isin(cls,['motorway','trunk','primary','secondary'])&(sub!='link')&OW)[0]; Q=[];Qa=[];Qh=[];Qk=[]
    on=set(kk.tolist())
    for k in cand:
        if k in on or P['seg_v'][k] is None: continue
        v=P['seg_v'][k]; a=P['seg_s'][k][0]; t=np.arange(0,a[-1],8.); xx=np.interp(t,a,VX[v]); yy=np.interp(t,a,VY[v]); hh=np.interp(t,a,VH[v])
        if len(xx)<2: continue
        Q.append(np.c_[xx,yy]);Qa.append(np.arctan2(np.gradient(yy),np.gradient(xx)));Qh.append(hh);Qk.append(np.full(len(xx),k))
    Q=np.vstack(Q);Qa=np.concatenate(Qa);Qh=np.concatenate(Qh); tr=cKDTree(Q); dd,jj=tr.query(np.c_[X,Y],k=12,distance_upper_bound=48)
    jj2=np.minimum(jj,len(Q)-1); dh=np.cos(Qa[jj2]-hd[:,None]); rx=Q[jj2,0]-X[:,None]; ry=Q[jj2,1]-Y[:,None]; lat=-np.sin(hd)[:,None]*rx+np.cos(hd)[:,None]*ry; al=np.cos(hd)[:,None]*rx+np.sin(hd)[:,None]*ry
    good=(dd<48)&(dh<-.95)&(lat>6)&(abs(al)<9)&(abs(Qh[jj2]-H[:,None])<6); lat2=np.where(good,lat,1e9); b=lat2.argmin(1); off=lat2[np.arange(len(g)),b]; oh=Qh[jj2[np.arange(len(g)),b]]-H
    has=clean((off<1e8)&ow&~lk,30,25); val=off<1e8
    if val.any(): off=np.interp(g,g[val],off[val]); oh=np.interp(g,g[val],oh[val])
    off=nd.gaussian_filter1d(nd.median_filter(off,41),20); oh=nd.gaussian_filter1d(nd.median_filter(oh,41),20)
    LW=np.where(mw|(c=='trunk'),3.6,3.2); own=np.where(ow|lk,0.,nl*LW/2+.2); own=nd.gaussian_filter1d(own,6); oppo=np.where(has,-off,np.where(ow|lk,0,-(nl*LW/2+.2)))
    typ=np.where(has,2,np.where(ow|lk,0,1)) # 0 none 1 street two-way 2 divided
    # neighbours: ramp / other road gaps on the right & left edge
    allv=np.nonzero(np.isin(cls,['motorway','trunk','primary','secondary','tertiary','unclassified','residential','service']))[0]; R=[];Rh=[]
    for k in allv:
        if k in on or P['seg_v'][k] is None: continue
        v=P['seg_v'][k]; a=P['seg_s'][k][0]; t=np.arange(0,a[-1]+.1,5.); R.append(np.c_[np.interp(t,a,VX[v]),np.interp(t,a,VY[v])]); Rh.append(np.interp(t,a,VH[v]))
    R=np.vstack(R);Rh=np.concatenate(Rh); rt=cKDTree(R); hw=nl*LW/2
    gapR=np.zeros(len(g),bool);gapL=np.zeros(len(g),bool)
    for i,l in enumerate(rt.query_ball_point(np.c_[X,Y],70)):
        if not l: continue
        l=np.array(l); a_=R[l]-[X[i],Y[i]]; la=np.sin(hd[i])*a_[:,0]-np.cos(hd[i])*a_[:,1]; lo=np.cos(hd[i])*a_[:,0]+np.sin(hd[i])*a_[:,1]; o=(abs(lo)<5)&(abs(Rh[l]-H[i])<2.2)
        e=own[i]+hw[i]; gapR[i]=(o&(la>e-3)&(la<e+7.5)).any()
        if typ[i]: e2=oppo[i]-hw[i]; gapL[i]=(o&(la<e2+3)&(la>e2-7.5)).any()
    gapR=nd.binary_dilation(gapR,iterations=3); gapL=nd.binary_dilation(gapL,iterations=3)
    # noise barriers from apartments/houses
    nb=np.zeros((2,len(g)),np.uint8)
    for sd in(0,1):
        w=np.zeros(len(g)); 
        for i in range(0,len(g),6):
            l=bt.query_ball_point([X[i],Y[i]],170)
            if not l: continue
            l=np.array(l); a_=np.c_[B['X'][l],B['Y'][l]]-[X[i],Y[i]]; la=np.sin(hd[i])*a_[:,0]-np.cos(hd[i])*a_[:,1]; o=(la>12) if sd==0 else (la<-25); tt=B['ty'][l]
            w[i:i+6]=(o&(tt==0)).sum()*3+(o&np.isin(tt,[1,2])&(abs(la)<95)).sum()*.35
        w=nd.uniform_filter1d(w,40); tall=clean(w>4.5,40,30)&mw&~tun; low=clean(w>1.6,40,30)&mw&~tun; nb[sd]=np.where(tall,2,np.where(low,1,0)); nb[sd][gapR if sd==0 else gapL]=0
    # toll plazas / junction names / signals
    line=cKDTree(np.c_[X,Y])
    def near(p,rad):
        a_,b_=line.query(p,distance_upper_bound=rad); o=np.nonzero(a_<rad)[0]; return o,b_[o],a_[o]
    o,b_,_=near(TB,42); tolls=[]
    for i in np.sort(b_):
        if (mw[i] or lk[i]) and (not tolls or (i-tolls[-1])*DS>400): tolls.append(int(i))
    o,b_,a_=near(J,30); ev={}
    for q_,i,di in zip(o,b_,a_):
        nm=Jn[q_]
        if nm and (mw[i]): 
            nm=re.sub(r'\s*(나들목|IC)$','IC',nm); nm=re.sub(r'\s*(분기점|JCT?)$','JC',nm); nm=re.sub('휴게소.*','휴게소',nm)
            if nm not in ev: ev[nm]=int(i)
    o,b_,_=near(SG,16); sig=[]
    for i in np.sort(b_):
        if not mw[i] and (not sig or (i-sig[-1])*DS>90): sig.append(int(i))
    # speed plan
    mins,dn,term,rest=SCH[r]; rng=np.random.default_rng(abs(hash(dn))%1000 if False else len(r)*7+3)
    vm=np.where(mw,101.,np.where(lk,58.,np.select([c=='motorway',c=='trunk',c=='primary',c=='secondary'],[70,62,50,42],30.)))/3.6
    svc=np.isin(c,['service']); vm=np.where(svc,18/3.6,vm); vm=np.minimum(vm,np.sqrt(1.25/np.maximum(abs(nd.gaussian_filter1d(cur,4)),1e-5))); 
    for i in tolls: vm[max(0,i-25):i+12]=np.minimum(vm[max(0,i-25):i+12],52/3.6)
    reststop=int(d['stops'][0]/d['length']*L/DS)+{'busan':27}.get(r,0); stops=[(reststop,900.,'rest')]
    for i in sig:
        if rng.random()<.42 and abs(i-reststop)>60 and i>30 and i<len(g)-30: stops.append((i-3,float(rng.uniform(14,48)),'signal'))
    stops.sort(); vm=np.maximum(vm,3.0)
    cong=np.clip(np.interp(km,[0,6,22,40,70,90],[1,1,.8,.45,.15,.1]),0,1)*(.65+.35*nd.gaussian_filter1d(rng.standard_normal(len(g)),220)*20).clip(.2,1.4)*mw
    cong=nd.gaussian_filter1d(cong,60)
    def plan(k):
        v=vm*(1-np.clip(k*cong,0,.82)-min(k,1.)*.0); v=np.where(mw,np.minimum(v,(101-10*max(k-.0,0))/3.6),v)*(1+.015*nd.gaussian_filter1d(np.random.default_rng(5).standard_normal(len(g)),150)*17)
        v[0]=0;v[-1]=0
        for i,_,_ in stops: v[i]=0
        v2=v*v
        ac=lambda vv: np.interp(vv,[0,8,16,28],[1.0,.8,.45,.2])
        for i in range(1,len(v2)): v2[i]=min(v2[i],v2[i-1]+2*ac(v2[i-1]**.5)*DS)
        for i in range(len(v2)-2,-1,-1): v2[i]=min(v2[i],v2[i+1]+2*.75*DS)
        v=np.sqrt(v2); return v,(2*DS/np.maximum(v[1:]+v[:-1],.05)).sum()+sum(z[1] for z in stops)
    lo_,hi_=0.,2.5; tgt=mins*60.
    v,tt=plan(0.); print(r,'free-flow %.1f min target %d'%(tt/60,mins),end=' ')
    if tt>tgt: # need slightly faster signals
        f_=max(0,(tgt-900-(tt-sum(z[1] for z in stops)))/max(1,sum(z[1] for z in stops[0:] if z[2]=='signal'))); stops=[(a,(b if z=='rest' else b*np.clip(f_,.15,1)),z) for a,b,z in stops]
    for _ in range(16):
        k=(lo_+hi_)/2; v,tt=plan(k)
        if tt<tgt: lo_=k
        else: hi_=k
    print('-> %.2f min k=%.2f'%(tt/60,k),'len %.1f km'%(L/1000),'max %.0f km/h'%(v.max()*3.6),'signals',len(sig),'stops',len(stops),'toll',[round(i*DS/1000,1) for i in tolls],'%.0fs'%(time.time()-t0))
    tl=[(int(a),int(b)) for a,b in runs(tun)]; tn=[]
    for a,b in tl:
        nm=next((nm for k_,nm in TUN[r] if a*DS/1000-1.2<k_<b*DS/1000+1.2),''); tn.append((a,b,nm))
    arr=dict(x=X,y=Y,h=H,cur=cur,own=own,opp=np.where(typ>0,oppo,0),oh=np.where(typ==2,oh,0),nl=nl,typ=typ,lk=lk,mw=mw,cls=c,tun=tun,br=br,gapR=gapR,gapL=gapL,nbR=nb[0],nbL=nb[1],v=v,lw=LW)
    # ref + limits
    pickle.dump(dict(arr=arr,stops=stops,tolls=tolls,ev=sorted(((i,nm) for nm,i in ev.items())),sig=sig,tun=tn,ref=ref,mins=mins,dest=dn,term=term,rest=rest,L=L,kk=kk),open(f'rt_{r}.pkl','wb'))
    print('   tunnels',len(tn),[(round(a*DS/1000,1),round((b-a)*DS),nm) for a,b,nm in tn if (b-a)*DS>1500],'opp%%  %.0f'%(100*(typ==2).mean()),'noise%% %.1f %.1f'%tuple(100*(nb>0).mean(1)),'gapR %.1f'%(100*gapR.mean()))
    print('   ',[f'{nm}@{i*DS/1000:.1f}' for i,nm in sorted((i,nm) for nm,i in ev.items())],flush=True)
