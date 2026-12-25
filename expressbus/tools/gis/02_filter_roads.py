import pyarrow.parquet as pq, pyarrow.compute as pc, numpy as np, shapely, pickle, time, json
from collections import Counter
t0=time.time()
t=pq.read_table('seg.parquet',filters=[('subtype','==','road')])
drv=['motorway','trunk','primary','secondary','tertiary','unclassified','residential','service','living_street']
t=t.filter(pc.is_in(t['class'],pc.cast(drv,'string') if False else __import__('pyarrow').array(drv)))
print(t.num_rows,time.time()-t0)
print(Counter(t['class'].to_pylist()).most_common(12)); print(Counter(t['subclass'].to_pylist()).most_common(8))
pq.write_table(t,'roads.parquet',compression='zstd')
m=t.filter(pc.equal(t['class'],'motorway'))
print('motorway',m.num_rows)
r=Counter()
for x in m['routes'].to_pylist():
    for q in (x or []): r[(q['ref'],q['name'],q['network'])]+=1
print(r.most_common(45))
for c in ['road_flags','level_rules','access_restrictions','speed_limits','destinations','width_rules','connectors','names']:
    v=[x for x in m[c].to_pylist() if x]; print(c,len(v),json.dumps(v[len(v)//2],ensure_ascii=False)[:500] if v else '')
