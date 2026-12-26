from q import *
import re
from collections import Counter
C={}
for s in N:
    w=f"owner like '{s} %' or owner like '{s},%'"
    try:
        r=get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'boro,count(distinct parid) as n','$where':f"({w}) and year='2025'",'$group':'boro'})
        print(s,{x.get('boro'):x['n'] for x in r},flush=True)
    except Exception as e: print(s,e, getattr(e,'read',lambda:b'')()[:300]); break
