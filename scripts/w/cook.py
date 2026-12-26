from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
U='https://datacatalog.cookcountyil.gov/resource/3723-97qp.json'
def f(a):
    s,mode=a
    w=f"starts_with(owner_address_name,'{s} ')" if mode=='first' else f"owner_address_name like '% {s}'"
    r=get(U,{'$select':'count(distinct pin) as n','$where':f"year='2025' and {w}"},50)
    return a,int(r[0]['n']) if isinstance(r,list) and r else str(r)[:80]
with ThreadPoolExecutor(6) as e: R=dict(e.map(f,[(s,m) for s in S for m in('last',)]))
for m in('last',): print(m,[R[s,m] for s in S])
json.dump({'first':[0]*18,'last':[R[s,'last'] for s in S]},open('cook.json','w'))
