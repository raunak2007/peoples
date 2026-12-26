from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
Z={'MD Montgomery':['208','209'],'MD Howard/Baltimore':['210','212'],'VA Fairfax area':['220','221'],'Boston+Quincy area':['021'],'Chicago':['606'],'NJ Middlesex/Somerset':['088','089'],'Seattle+Eastside':['980','981'],'Atlanta area':['300','303'],'check Queens':['113'],'check Philadelphia':['191'],'check Irvine/OC':['926']}
def one(j):
    p,z,s=j; ids=set(); skip=0; bad=0
    while skip<=1000:
        r=get('https://npiregistry.cms.hhs.gov/api/',{'version':'2.1','last_name':s,'postal_code':z+'*','enumeration_type':'NPI-1','limit':200,'skip':skip},25)
        if 'results' not in r: bad=1;break
        for x in r['results']:
            if x['basic'].get('last_name','').upper()==s and any(a['address_purpose']=='LOCATION' and a['postal_code'].startswith(z) for a in x['addresses']): ids.add(x['number'])
        if len(r['results'])<200: break
        skip+=200
    return p,s,ids,bad
J=[(p,z,s) for p,zs in Z.items() for z in zs for s in S]
D=defaultdict(lambda:defaultdict(set)); B=0
with ThreadPoolExecutor(6) as e:
    for p,s,i,b in e.map(one,J): D[p][s]|=i; B+=b
print('failed',B,'of',len(J))
O={p:[len(D[p][s]) for s in S] for p in Z}; json.dump(O,open('npi.json','w'))
for p,v in O.items(): print(p,sum(v),v)
