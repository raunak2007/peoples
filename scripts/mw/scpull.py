import sys,csv,pandas as pd
C={'037':'LA','059':'Orange','065':'Riverside','071':'San Bernardino','111':'Ventura','025':'Imperial','073':'San Diego'}
from collections import Counter,defaultdict
Q=defaultdict(Counter)
for r in csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')):
    if r[0]=='06': Q[int(r[3])][r[1]]+=1
cm={k:C.get(c.most_common(1)[0][0]) for k,c in Q.items()}; print('split',[(k,dict(c)) for k,c in Q.items() if len(c)>1 and any(x in C for x in c)])
U="PUMA HISP AGEP SCHL POBP CIT YOEP NOP PWGTP".split(); o=[];n=0
for x in pd.read_csv(sys.stdin.buffer,usecols=U,chunksize=400000,low_memory=False):
    n+=len(x); x=x.apply(pd.to_numeric,errors="coerce"); x['co']=x.PUMA.map(cm); o.append(x[x.co.notna()])
d=pd.concat(o); d.to_pickle('sc.pkl'); print('ca rows',n,len(d))
