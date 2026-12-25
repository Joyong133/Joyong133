import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.parquet as pq, sys, os, time
from concurrent.futures import ThreadPoolExecutor
theme,typ,out=sys.argv[1:4]; bbox=tuple(float(v) for v in sys.argv[4].split(','))
cols=sys.argv[5].split(',')
p=os.environ.get('HTTPS_PROXY') or os.environ['https_proxy']
s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=p,tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in fs.S3FileSystem.__init__.__doc__ else None
if s3 is None:
    fs.initialize_s3 if False else None
    s3=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=p)
base=f'overturemaps-us-west-2/release/2026-12-16.0/theme={theme}/type={typ}/'
t0=time.time()
files=[f.path for f in s3.get_file_info(fs.FileSelector(base))]
x0,y0,x1,y1=bbox
flt=(pc.field('bbox','xmin')<x1)&(pc.field('bbox','xmax')>x0)&(pc.field('bbox','ymin')<y1)&(pc.field('bbox','ymax')>y0)
d=ds.dataset(files,filesystem=s3,format='parquet')
print(len(files),'files',time.time()-t0,flush=True)
if cols==['?']:
    print(d.schema); sys.exit()
t=d.to_table(filter=flt,columns=cols)
pq.write_table(t,out,compression='zstd'); print(t.num_rows,os.path.getsize(out),time.time()-t0)
