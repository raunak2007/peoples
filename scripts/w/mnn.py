from q import *
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
own=lambda s:(s,get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'block,count(distinct parid) as n','$where':f"(owner like '{s} %' or owner like '{s},%') and year='2026' and boro='1'",'$group':'block','$limit':50000},60))
with ThreadPoolExecutor(6) as e:
    a=e.submit(get,'https://data.cityofnewyork.us/resource/64uk-42ks.json',{'$select':'block,cd,count(*) as n','$where':"borocode='1'",'$group':'block,cd','$limit':50000},60); o=list(e.map(own,S)); a=a.result()
M=defaultdict(Counter); [M[int(x['block'])].update({x['cd']:int(x['n'])}) for x in a if 'cd' in x]
D=defaultdict(Counter); lost=0
for s,r in o:
    assert isinstance(r,list),r
    for x in r:
        b=int(x['block']); 
        if b in M: D[M[b].most_common(1)[0][0]][s]+=int(x['n'])
        else: lost+=int(x['n'])
json.dump(D,open('mnn.json','w')); print('lost',lost,{c:[sum(v.values()),v['ZHENG'],v['ZHANG'],v['LIN']] for c,v in sorted(D.items())})
