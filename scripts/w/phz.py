from q import *
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
def f(s): return s,get('https://phl.carto.com/api/v2/sql',{'q':f"select left(zip_code,5) z,count(*) n from opa_properties_public where owner_1 like '{s} %' group by 1"},50)
with ThreadPoolExecutor(5) as e: R=list(e.map(f,S))
D={}
for s,r in R:
    assert 'rows' in r,(s,r)
    for x in r['rows']: D.setdefault(x['z'] or '?',{})[s]=x['n']
json.dump(D,open('phz.json','w')); print({z:sum(v.values()) for z,v in sorted(D.items(),key=lambda t:-sum(t[1].values()))})
