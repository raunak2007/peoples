from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
SY=['11791','11753','11803','11797','11801']; 
def one(j):
    z,s=j; ids=set()
    for _ in range(3):
        r=get('https://npiregistry.cms.hhs.gov/api/',{'version':'2.1','last_name':s,'postal_code':z+'*','enumeration_type':'NPI-1','limit':200},15)
        if 'results' in r: break
    else: return z,s,None
    for x in r['results']:
        if x['basic'].get('last_name','').upper()==s: ids.add(x['number'])
    return z,s,ids
J=[(z,s) for z in SY+['115','110','118','117'] for s in S]
with ThreadPoolExecutor(8) as e: R={(z,s):i for z,s,i in e.map(one,J)}
print('failed',[k for k,v in R.items() if v is None])
g=lambda zs:[len(set().union(*[R[z,s] or set() for z in zs])) for s in S]
o={'syosset':g(SY),'by':{z:g([z]) for z in SY},'nassau':g(['115','110','118']+SY)}; print(o); json.dump(o,open('sy_npi.json','w'))
