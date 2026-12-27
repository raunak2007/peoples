import sys,pandas as pd
U="PUMA HISP RAC1P AGEP SCHL POBP ANC1P ANC2P PWGTP".split(); o=[];n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=400000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); o.append(x[x.PUMA.between(7300,7399)])
pd.concat(o).to_pickle('sd.pkl'); print('ca rows',n,len(pd.concat(o)))
