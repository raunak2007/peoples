import subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor
F='''
import sys,pandas as pd
s=sys.argv[1]; U="STATE PUMA HISP RAC1P RACASN RAC2P19 RAC2P24 ANC1P ANC2P AGEP SCH SCHG POBP CIT YOEP RELSHIPP MIGSP PWGTP".split(); o=[];n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=300000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x["k"]=(x.STATE*100000+x.PUMA).astype(int); o.append(x[x.SCHG.isin([15,16])])
pd.concat(o).to_pickle(f"../col/p/{s}.pkl"); open(f"../col/p/{s}.t","w").write("x")
print(s,"rows",n,flush=True)
'''
src=open('getas.py').read(); exec(src[src.index("def go(s)"):].replace('asn/','../col/p/'))
