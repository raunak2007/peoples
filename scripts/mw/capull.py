import sys,pandas as pd
U="PUMA HISP AGEP SCHL POBP CIT YOEP NOP PWGTP".split(); o=[];n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=400000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); T=x.groupby('PUMA').PWGTP.sum(); o.append((x[x.HISP==2],T))
pd.concat([a for a,_ in o]).to_pickle('cam.pkl'); pd.concat([t for _,t in o]).groupby(level=0).sum().to_pickle('cat.pkl'); print('ca rows',n)
