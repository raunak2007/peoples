import json,numpy as np
from collections import defaultdict
P='./'
U=defaultdict(lambda:[0,0.]); R=[]
st=lambda u:u[:u.index('.',4)]
us=defaultdict(dict); mm=[]
for l in open(P+'pb/mx.csv'):
    _,c,u,f,s=l.split(',')
    if c=='US': us[f][u]=float(s)
    elif c=='MX': mm.append((u,f,float(s)))
W=defaultdict(float)
for f,d in us.items():
    t=sum(d.values())
    for u,s in d.items(): W[u]+=s/len(us)
def agg(w):
    T=defaultdict(float)
    for u,x in w.items(): T[st(u)]+=x
    A=[[f,s,v/T[s]] for f,d in us.items() for s,v in (lambda q:q.items())((lambda q:[q.__setitem__(st(u),q[st(u)]+x*w[u]) for u,x in d.items()] and q)(defaultdict(float)))]
    K=defaultdict(float)
    for u,f,s in mm: K[(st(u),st(f))]+=s*w[u]*w[f]/T[st(u)]/T[st(f)]
    return A,[[a,b,v] for (a,b),v in K.items()]
N=json.load(open('agg.json'))['N']
for n,g in(('w1',1),('w2',.5)):
    A,K=agg({u:x**g for u,x in W.items()}); json.dump({'N':N,'A':A,'K':K},open(f'agg_{n}.json','w'))
