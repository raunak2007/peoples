from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
def f(a):
    d,s=a
    return a,get('https://data.ny.gov/resource/yg7h-zjbf.json',{'$select':'business_zip,license_holder_name','$where':f"upper(county)='NASSAU' and (upper(license_holder_name) like '{s} %' or upper(license_holder_name) like '{s},%' or upper(license_holder_name) like '% {s}')",'$limit':5000},40)
print(get('https://data.ny.gov/resource/yg7h-zjbf.json',{'$select':'license_holder_name','$where':"upper(county)='NASSAU' and upper(license_holder_name) like '%CHEN%'",'$limit':1},20).__class__)
with ThreadPoolExecutor(5) as e: R=dict(e.map(f,[(0,s) for s in S]))
SY=('11791','11753','11803','11797','11801'); fst=Counter();lst=Counter();N=[];Y=[]
for (_,s),r in R.items():
    if not isinstance(r,list): print('ERR',s,str(r)[:100]); N.append(0);Y.append(0);continue
    u={(x['license_holder_name'].upper(),x['business_zip'][:5]) for x in r}
    fst[s]=sum(n.replace(',',' ').split()[0]==s for n,_ in u); lst[s]=sum(n.split()[-1]==s for n,_ in u)
    N.append(len(u)); Y.append(sum(z in SY for _,z in u))
print('first',[fst[s] for s in S]);print('last',[lst[s] for s in S]);print('nassau',N);print('syosset',Y); json.dump({'n':N,'y':Y},open('sy_re.json','w'))
U='https://services7.arcgis.com/u68hBtg9YrRh9HYX/arcgis/rest/services/opengov_feature_service/FeatureServer'
d=get(U,{'f':'json'},20)
for l in d.get('layers',[])[:5]: print(l['name'],[x['name'] for x in get(f"{U}/{l['id']}",{'f':'json'},20).get('fields',[])])
