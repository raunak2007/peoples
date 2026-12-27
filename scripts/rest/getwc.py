import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd,numpy as np
s=sys.argv[1]; U="STATE PUMA HISP RAC1P AGEP SCHL POBP OCCP ESR MIL MIGSP PWGTP PERNP".split(); o=[];n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=300000,low_memory=False):
    n+=len(x); x=x[x.AGEP>=25].apply(pd.to_numeric,errors="coerce").fillna(-1); x["k"]=x.STATE*100000+x.PUMA
    o.append(x.drop(columns=["STATE","PUMA"]).astype("int32"))
pd.concat(o).to_pickle(f"wc/{s}.pkl"); open(f"wc/{s}.t","w").write("x")
print(s,"rows",n,flush=True)
'''
src=open('getas.py').read(); exec(src[src.index("def go(s)"):].replace('asn/','wc/'))
