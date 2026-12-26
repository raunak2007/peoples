from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']
U='https://data.texas.gov/resource/ahis-pci3.json'
r=get(U,{'$limit':1},20); print([k for k in r[0]] if isinstance(r,list) else r)
f=lambda s:get(U,{'$select':'count(distinct propid) as n','$where':f"starts_with(upper(ownername),'{s} ') or starts_with(upper(ownername),'{s},')"},40)
with ThreadPoolExecutor(5) as e: o=list(e.map(f,S))
v=[int(x[0]['n']) if isinstance(x,list) and x else str(x)[:120] for x in o]; print(v); json.dump(v,open('collin.json','w'))
