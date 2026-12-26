import json
from collections import Counter,defaultdict
P={}
for f in('de','audt'):
    for l,k,z,c,p,pc in json.load(open(f'ec_{f}.json')): P[(l,k,z)]=(c,p)
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
C=defaultdict(Counter); PR=defaultdict(Counter); F=defaultdict(Counter)
for (l,k,z),(c,p) in P.items(): C[f'{p}|{c}'][l]+=1; PR[p][l]+=1; F[z][l]+=1
json.dump(dict(C=C,PR=PR,F=F),open('ecn.json','w'))
n=lambda d:sum(d[s] for s in S)
print(len(P),{p:n(d) for p,d in sorted(PR.items(),key=lambda x:-n(x[1]))[:10]})
for c,d in sorted(C.items(),key=lambda x:-n(x[1]))[:40]: print(c,n(d),[d[s] for s in S],'HK-spelt',sum(d.values())-n(d))
