import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd
s=sys.argv[1]; U="STATE PUMA HISP RAC1P RAC2P19 RAC2P24 ESR INDP OCCP POBP LANP SEX PWGTP ANC1P ANC2P COW".split(); o=[]; n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=200000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x=x[x.ESR.isin([1,2])&(x.RAC1P==2)]; o.append(x.fillna(-9).astype("int32"))
d=pd.concat(o,ignore_index=True); d["k"]=d.STATE*100000+d.PUMA; d.drop(columns=["STATE","PUMA","ESR"]).to_pickle(f"blk/{s}.pkl"); print(s,"rows",n,"employed",len(d),flush=True)
'''
def go(s):
    if os.path.exists(f'blk/{s}.pkl'): return
    r=subprocess.run(['bash','-o','pipefail','-c',f'curl -sS --fail --retry 3 https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_p{s}.zip | funzip | "{sys.executable}" -W ignore -c "$F" {s}'],env={**os.environ,'F':F},capture_output=True,text=True)
    e='funzip error' in r.stderr; print(r.stdout.strip(),'ERR '+r.stderr[-200:] if e or 'rows' not in r.stdout else '',flush=True)
    if e and os.path.exists(f'blk/{s}.pkl'): os.remove(f'blk/{s}.pkl')
S='ca tx fl ny pa il oh nc mi ga nj va wa az in tn ma mo wi mn co md sc al ky la or ok ct ut nv ia ar ks ms nm ne id hi wv nh me ri mt de sd nd ak dc vt wy'.split()
with ThreadPoolExecutor(6) as e: list(e.map(go,S))
print('files',len(os.listdir('blk')))
