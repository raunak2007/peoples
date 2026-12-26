import json,urllib.request,urllib.parse,ssl,sys,time,concurrent.futures as F
sys.path.insert(0,'.')
from cs import CL
c=ssl.create_default_context(cafile='/etc/ssl/cert.pem'); ST=sys.argv[1].split(',')
top=[(n,s) for v in CL.values() for n in v for s in ST]
def g(a):
    n,s=a; o=[]
    for sk in range(0,1200,200):
        for t in range(3):
            try:
                u='https://npiregistry.cms.hhs.gov/api/?'+urllib.parse.urlencode(dict(version='2.1',last_name=n,state=s,enumeration_type='NPI-1',limit=200,skip=sk)); j=json.load(urllib.request.urlopen(u,timeout=20,context=c)); break
            except Exception as e: j={}; time.sleep(1)
        r=j.get('results') or []
        for x in r:
            b=x['basic']
            if b.get('last_name','').upper()!=n: continue
            ad=[z for z in x['addresses'] if z['address_purpose']=='LOCATION'][0]
            if ad['state']==s: o.append((x['number'],n,b.get('first_name','').upper(),b.get('middle_name','').upper(),ad['city'].upper(),s,ad['postal_code'][:5]))
        if len(r)<200: break
    return o
t0=time.time()
with F.ThreadPoolExecutor(8) as x: R=[y for o in x.map(g,top) for y in o]
import hashlib
R=[(hashlib.sha256(str(y[0]).encode()).hexdigest()[:10],)+y[1:] for y in R]
json.dump(R,open(f'n_{ST[0]}.json','w')); print(ST,len(top),len(R),round(time.time()-t0))
