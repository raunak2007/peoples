import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd
s=sys.argv[1]; U="STATE PUMA HISP RAC1P RACASN RAC2P19 RAC2P24 ANC1P ANC2P AGEP SCHL POBP CIT YOEP NOP PWGTP".split(); o=[];n=0;T=[];X=[]
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=300000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x["k"]=(x.STATE*100000+x.PUMA).astype(int); T.append(x.groupby("k").PWGTP.sum())
    o.append(x[x.NOP.between(1,8)&((x.RACASN==1)|x.ANC1P.between(600,799)|x.ANC2P.between(600,799))])
    if s in("tx","il","in"): X.append(x[x.HISP==2])
pd.concat(o).to_pickle(f"nop/{s}.pkl"); pd.concat(T).groupby(level=0).sum().to_pickle(f"nop/{s}.t")
if X: pd.concat(X).to_pickle(f"nop/{s}.mx")
print(s,"rows",n,flush=True)
'''
def go(s):
    if os.path.exists(f'nop/{s}.t'): return
    r=subprocess.run(['bash','-o','pipefail','-c',f'curl -sS --fail --retry 3 https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_p{s}.zip | funzip | "{sys.executable}" -W ignore -c "$F" {s}'],env={**os.environ,'F':F},capture_output=True,text=True)
    print(r.stdout.strip(),'ERR '+r.stderr[-200:] if 'funzip error' in r.stderr or 'rows' not in r.stdout else '',flush=True)
S='ca tx fl ny pa il oh nc mi ga nj va wa az in tn ma mo wi mn co md sc al ky la or ok ct ut nv ia ar ks ms nm ne id hi wv nh me ri mt de sd nd ak dc vt wy'.split()
with ThreadPoolExecutor(7) as e: list(e.map(go,S))
