from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
Z={'NJ north':['070','071','072','073','074','075','076','078','079'],'NJ central':['077','085','086','087','088','089'],'NJ south':['080','081','082','083','084'],'Dallas area':['750','751','752','753','760','761','762']}
def one(j):
    p,z,s=j; ids=set(); skip=0
    while skip<=1000:
        for _ in range(2):
            r=get('https://npiregistry.cms.hhs.gov/api/',{'version':'2.1','last_name':s,'postal_code':z+'*','enumeration_type':'NPI-1','limit':200,'skip':skip},15)
            if 'results' in r: break
        else: return p,s,ids,1
        for x in r['results']:
            if x['basic'].get('last_name','').upper()==s and any(a['address_purpose']=='LOCATION' and a.get('postal_code','').startswith(z) for a in x['addresses']): ids.add(x['number'])
        if len(r['results'])<200: break
        skip+=200
    return p,s,ids,0
J=[(p,z,s) for p,zs in Z.items() for z in zs for s in S]
D=defaultdict(lambda:defaultdict(set)); B=0
with ThreadPoolExecutor(8) as e:
    for p,s,i,b in e.map(one,J): D[p][s]|=i; B+=b
print('failed',B,'of',len(J)); O={p:[len(D[p][s]) for s in S] for p in Z}; json.dump(O,open('npi4.json','w'))
for p,v in O.items(): print('NPI',p,sum(v[:8]),v)
