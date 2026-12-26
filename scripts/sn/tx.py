from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','SHEN','GU','LU','XU','ZHU','QIAN','YAO','ZHAO','MA','GUO','HAN','SUN','GAO']
def f(s):
    r=get('https://data.texas.gov/resource/7358-krk7.json',{'$select':'mailing_address_county as c,count(distinct owner_name) as n','$where':f"starts_with(owner_name,'{s}, ') and mailing_address_county in('HARRIS','FORT BEND','COLLIN','DALLAS','TRAVIS')",'$group':'c'},40)
    return s,{x['c']:int(x['n']) for x in r} if isinstance(r,list) else r
with ThreadPoolExecutor(6) as e: R=dict(e.map(f,S))
json.dump(R,open('tx.json','w'))
for c in('HARRIS','FORT BEND','COLLIN','DALLAS','TRAVIS'): print('TX',c,[R[s].get(c,0) for s in S])
