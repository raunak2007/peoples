import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd
s=sys.argv[1]; U="STATE PUMA HISP RAC1P AGEP SCHL POBP PWGTP".split(); g=[]; n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=400000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x=x[x.AGEP>=25]
    x["k"]=(x.STATE*100000+x.PUMA).astype(int); x["ba"]=x.SCHL>=21; x["wh"]=(x.RAC1P==1)&(x.HISP==1); x["ag"]=pd.cut(x.AGEP,[0,44,64,200],labels=[0,1,2]).astype(int); x["b"]=x.POBP.where(x.POBP<60,99).astype(int); x["w2"]=x.PWGTP.astype(float)**2
    g.append(x.groupby(["k","b","ag","wh","ba"]).agg(w=("PWGTP","sum"),w2=("w2","sum"),n=("w2","size")))
pd.concat(g).groupby(level=[0,1,2,3,4]).sum().reset_index().to_pickle(f"ea/{s}.pkl"); print(s,"rows",n,flush=True)
'''
def go(s):
    if os.path.exists(f'ea/{s}.pkl'): return
    r=subprocess.run(['bash','-o','pipefail','-c',f'curl -sS --fail --retry 3 https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_p{s}.zip | funzip | "{sys.executable}" -W ignore -c "$F" {s}'],env={**os.environ,'F':F},capture_output=True,text=True)
    print(r.stdout.strip(),'ERR '+r.stderr[-200:] if 'funzip error' in r.stderr or 'rows' not in r.stdout else '',flush=True)
S='ca tx fl ny pa il oh nc mi ga nj va wa az in tn ma mo wi mn co md sc al ky la or ok ct ut nv ia ar ks ms nm ne id hi wv nh me ri mt de sd nd ak dc vt wy'.split()
with ThreadPoolExecutor(7) as e: list(e.map(go,S))
