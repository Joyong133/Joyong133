import pickle,numpy as np,struct,json,zstandard,re
def dd(a):
    a=np.round(a).astype(np.int64); b=np.diff(a,prepend=0); c=np.diff(b,prepend=0); c=c.astype(np.int32); o=c.view(np.uint8).reshape(-1,4); return b''.join(o[:,i].tobytes() for i in range(4))
for r in 'busan gangneung gwangju daegu'.split():
    d=pickle.load(open(f'rt_{r}.pkl','rb')); a=d['arr']; n=len(a['x']); x0,y0=round(a['x'].mean()),round(a['y'].mean())
    CI=dict(motorway=0,trunk=1,primary=2,secondary=3,tertiary=4,unclassified=5,residential=6,living_street=7,service=8); cl=np.array([CI[c] for c in a['cls']],np.uint8)
    fl=a['mw']*1|a['lk']*2|a['tun']*4|a['br']*8|a['gapR']*16|a['gapL']*32
    raw=struct.pack('<IIfdd',0x3152424b,n,4.0,x0,y0)+dd((a['x']-x0)*1e4)+dd((a['y']-y0)*1e4)+dd(a['h']*1e4)
    for k,s in(('v',1000),('own',100),('opp',100),('oh',100)): raw+=np.round(a[k]*s).astype('<i2').tobytes()
    for q in(a['nl'],a['typ'],fl,a['nbR'],a['nbL'],cl,np.round(a['lw']*10)): raw+=np.asarray(q).astype(np.uint8).tobytes()
    z=zstandard.ZstdCompressor(level=19).compress(raw); open(f'out/{r}.rte','wb').write(struct.pack('<II',len(raw),len(z))+z)
    ev=[]; last={}
    for i,nm in d['ev']:
        for p in re.split(';',nm):
            p=p.strip().replace(' 휴게소','휴게소').replace('(하이패스)','').replace('하이패스IC','IC').replace(' 하이패스','').replace('하이패스','').replace('분기점','JC').strip()
            if not re.search('(IC|JC|휴게소|TG)$',p): p+='IC'
            base=re.sub('(IC|JC)$','',p)
            if base in last and i-last[base]<900: continue
            last[base]=i; ev.append(dict(i=int(i),name=p,type='rest' if '휴게소' in p else ('jc' if p.endswith('JC') else 'ic')))
    json.dump(dict(id=r,n=n,ds=4.0,len=d['L'],mins=d['mins'],dest=d['dest'],terminal=d['term'],rest=d['rest'],origin='센트럴시티터미널' if r=='gwangju' else '서울고속버스터미널',stops=[dict(i=int(a_),dur=b_,kind=k_) for a_,b_,k_ in d['stops']],tolls=d['tolls'],events=ev,signals=d['sig'],tunnels=[dict(a=int(a_),b=int(b_),name=c_) for a_,b_,c_ in d['tun']]),open(f'out/{r}.json','w'),ensure_ascii=False)
    print(r,n,len(z)//1024,'KB events',len(ev))
