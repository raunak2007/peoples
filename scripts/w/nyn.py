from q import *
import csv,io
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
def pl(b):
    r=get('https://data.cityofnewyork.us/resource/64uk-42ks.json',{'$select':'block,cd,count(*) as n','$where':f"borocode='{b}'",'$group':'block,cd','$limit':50000},90); return b,r
def own(s):
    r=get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'boro,block,count(distinct parid) as n','$where':f"(owner like '{s} %' or owner like '{s},%') and year='2026' and boro in('3','4')",'$group':'boro,block','$limit':50000},100); return s,r
with ThreadPoolExecutor(6) as e: a=e.map(pl,'34'); o=list(e.map(own,S)); a=list(a)
M=defaultdict(Counter)
for b,r in a:
    assert isinstance(r,list),r
    for x in r:
        if 'cd' in x: M[b,int(x['block'])][x['cd']]+=int(x['n'])
D=defaultdict(Counter); lost=0
for s,r in o:
    if not isinstance(r,list): print('ERR',s,r); continue
    for x in r:
        k=(x['boro'],int(x['block'])); n=int(x['n'])
        if k in M: D[M[k].most_common(1)[0][0]][s]+=n
        else: lost+=n
print('unplaced',lost,'blocks split between districts',sum(len(c)>1 for c in M.values()),'of',len(M)); json.dump(D,open('nyn.json','w'))
print('boro totals',{b:[sum(D[c][s] for c in D if c[0]==b) for s in S[:8]] for b in '34'})
print({c:sum(D[c].values()) for c in sorted(D)})
