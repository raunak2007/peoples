from q import *
import json
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict,Counter
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
P=['930','913','972','970','190','194','554','553','331','332','631','630','432','430','441']
def one(j):
    z,s=j; o={}; sk=0
    while sk<=1000:
        for _ in range(3):
            r=get('https://npiregistry.cms.hhs.gov/api/',{'version':'2.1','last_name':s,'postal_code':z+'*','enumeration_type':'NPI-1','limit':200,'skip':sk},15)
            if 'results' in r: break
        else: return s,o,1
        for x in r['results']:
            if x['basic'].get('last_name','').upper()!=s: continue
            for a in x['addresses']:
                if a['address_purpose']=='LOCATION' and a.get('postal_code','').startswith(z): o[x['number']]=a['postal_code'][:5]
        if len(r['results'])<200: break
        sk+=200
    return s,o,0
D=defaultdict(Counter); B=0
with ThreadPoolExecutor(8) as e:
    for s,o,b in e.map(one,[(z,s) for z in P for s in S]):
        B+=b
        for z in o.values(): D[z][s]+=1
json.dump(D,open('npi9.json','w')); print('NPI fail',B,{p:sum(sum(v.values()) for z,v in D.items() if z[:3]==p) for p in P})
