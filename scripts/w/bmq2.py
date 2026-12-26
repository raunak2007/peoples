from q import *
import time
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split(); B='https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/MassachusettsPropertyTaxParcels/MapServer/4/query'
def f(s):
    for _ in range(2):
        g='TOWN_ID,CITY' if s=='CHEN' else 'TOWN_ID'
        r=get(B,{'f':'json','where':f"OWNER1 LIKE '{s[0]}{s[1:].lower()} %' OR OWNER1 LIKE '{s[0]}{s[1:].lower()},%'",'groupByFieldsForStatistics':g,'outStatistics':'[{"statisticType":"count","onStatisticField":"OBJECTID","outStatisticFieldName":"N"}]'},50)
        if 'features' in r: return s,[x['attributes'] for x in r['features']],r.get('exceededTransferLimit')
    return s,None,str(r)[:150]
t=time.time()
with ThreadPoolExecutor(6) as e: R=list(e.map(f,S))
D={};C={}
for s,r,x in R:
    if r is None: print('ERR',s,x); continue
    for a in r:
        k=str(a['TOWN_ID']); D.setdefault(k,{}); D[k][s]=D[k].get(s,0)+a['N']
        if 'CITY' in a: C.setdefault(k,{})[a['CITY']]=a['N']
    if x: print('truncated',s)
json.dump([D,{k:max(v,key=v.get) for k,v in C.items()}],open('bmq_lc.json','w')); print(round(time.time()-t),{s:sum(d.get(s,0) for d in D.values()) for s in S})
T=json.load(open('bmq_lc.json'))[1]; print({k:(T.get(k),sum(D.get(k,{}).values())) for k in '243 40 244 336 65 133 46 189 73 199 317 335 220 285 50 266 307 2 330 67 37 288 315 198 333 155 48 342 23 347 178 246 344 165 176 274 93 49 314 10 26 207 308 35 100 160 56'.split()})
