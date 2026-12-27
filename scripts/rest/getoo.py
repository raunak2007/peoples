import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd,numpy as np
s=sys.argv[1]; U="STATE PUMA HISP RAC1P RAC2P19 RAC2P24 AGEP SCHL POBP CIT OCCP ESR MIGSP PWGTP PERNP".split(); o=[];n=0;T=[]
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=300000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x["k"]=(x.STATE*100000+x.PUMA).astype(int)
    o.append(x[(x.RAC1P==6)&(x.HISP==1)&(x.AGEP>=18)])
    y=x[(x.AGEP>=25)&(x.POBP<60)]; y=y.assign(ba=y.SCHL>=21,ag=np.where(y.AGEP<45,1,2)); T.append(y.groupby(["k","POBP","ba","ag"]).PWGTP.sum())
pd.concat(o).to_pickle(f"oos/{s}.pkl"); pd.concat(T).groupby(level=[0,1,2,3]).sum().to_pickle(f"oos/{s}.t")
print(s,"rows",n,flush=True)
'''
src=open('getas.py').read(); exec(src[src.index("def go(s)"):].replace('asn/','oos/'))
