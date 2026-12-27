import sys,pandas as pd
U="PUMA HISP RAC1P AGEP SCHL POBP CIT YOEP NOP PWGTP".split(); o=[];n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=400000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); o.append(x[x.PUMA.between(7300,7399)])
d=pd.concat(o); d.to_pickle('sdm.pkl'); print('ca rows',n,len(d))
