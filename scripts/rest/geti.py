import subprocess,sys,gzip,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,gzip
s=sys.argv[1]; I=sys.stdin.buffer; h=I.readline().decode().strip().replace('"','').split(',')
a,b=h.index('RAC2P19'),h.index('RAC2P24'); m=max(a,b)+1; n=k=0
o=gzip.open('di/'+s+'.part','wb',compresslevel=3); o.write((','.join(h)+chr(10)).encode()); L=len(h); bad=0
A={b'038',b'38'}; B={b'4015'}
for l in I:
    n+=1; f=l.split(b',',m)
    if f[a].strip(b'"') in A or f[b].strip(b'"') in B:
        k+=1; bad+= l.count(b',')+1!=L; o.write(l)
o.close(); print(s,'rows',n,'indian',k,'badcols',bad,flush=True)
'''
def go(s):
    if os.path.exists(f'di/{s}.gz'): return
    r=subprocess.run(['bash','-o','pipefail','-c',f'curl -sS --fail --retry 3 https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_p{s}.zip | funzip | "{sys.executable}" -c "$F" {s}'],env={**os.environ,'F':F},capture_output=True,text=True)
    print(r.stdout.strip(),'|',r.returncode,r.stderr.strip()[:150],flush=True)
    if 'indian' in r.stdout and 'funzip error' not in r.stderr: os.rename(f'di/{s}.part',f'di/{s}.gz')
S='ca ny tx fl nj il pa ma wa va oh ga nc md mi az in tn mo wi mn co sc al ky la or ok ct ut nv ia ar ks ms nm ne id hi wv nh me ri mt de sd nd ak dc vt wy'.split()
with ThreadPoolExecutor(7) as e: list(e.map(go,S))
print('files',len([x for x in os.listdir('di') if x.endswith('.gz')]))
