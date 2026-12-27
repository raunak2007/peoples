import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd
s=sys.argv[1]; U="STATE PUMA HISP RAC1P AGEP SCHL SEX POBP ANC1P ANC2P PINCP ADJINC ESR PWGTP".split(); o=[]; n=0; g=[]
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=200000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x=x[x.AGEP>=25]; x["ba"]=x.SCHL>=21
    y=x[x.POBP<60]; g.append(y.assign(wh=(y.RAC1P==1)&(y.HISP==1),mv=y.POBP!=y.STATE,yg=y.AGEP<65).groupby(["wh","mv","yg","ba"]).PWGTP.sum())
    o.append(x[x.RAC1P==2].fillna(-9))
d=pd.concat(o,ignore_index=True); d["k"]=(d.STATE*100000+d.PUMA).astype(int); d.to_pickle(f"edu/{s}.pkl"); pd.concat(g).groupby(level=[0,1,2,3]).sum().to_pickle(f"edu/{s}.agg"); print(s,"rows",n,"black25",len(d),flush=True)
'''
def go(s):
    if os.path.exists(f'edu/{s}.agg'): return
    r=subprocess.run(['bash','-o','pipefail','-c',f'curl -sS --fail --retry 3 https://www2.census.gov/programs-surveys/acs/data/pums/2024/5-Year/csv_p{s}.zip | funzip | "{sys.executable}" -W ignore -c "$F" {s}'],env={**os.environ,'F':F},capture_output=True,text=True)
    e='funzip error' in r.stderr or 'rows' not in r.stdout; print(r.stdout.strip(),'ERR '+r.stderr[-200:] if e else '',flush=True)
S='ca tx fl ny pa il oh nc mi ga nj va wa az in tn ma mo wi mn co md sc al ky la or ok ct ut nv ia ar ks ms nm ne id hi wv nh me ri mt de sd nd ak dc vt wy'.split()
with ThreadPoolExecutor(6) as e: list(e.map(go,S))
