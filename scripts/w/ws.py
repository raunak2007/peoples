from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
WZ='90024 90025 90034 90035 90049 90064 90066 90067 90073 90077 90094 90095 90045 90272 90291 90292 90210 90211 90212 90230 90232 90401 90402 90403 90404 90405'.split()
P=['900','902','904']
def one(j):
    z,s=j; ids=set(); skip=0
    while skip<=1000:
        for _ in range(3):
            r=get('https://npiregistry.cms.hhs.gov/api/',{'version':'2.1','last_name':s,'postal_code':z+'*','enumeration_type':'NPI-1','limit':200,'skip':skip},15)
            if 'results' in r: break
        else: return s,None
        ids|={x['number'] for x in r['results'] if x['basic'].get('last_name','').upper()==s and any(a['address_purpose']=='LOCATION' and a['postal_code'][:5] in WZ for a in x['addresses'])}
        if len(r['results'])<200: break
        skip+=200
    return s,ids
with ThreadPoolExecutor(8) as e: R=list(e.map(one,[(z,s) for z in P for s in S]))
v=[len(set().union(*[i or set() for t,i in R if t==s])) for s in S]; print('failed',sum(i is None for _,i in R),sum(v),v); json.dump(v,open('ws.json','w'))
