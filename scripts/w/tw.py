from q import *
from concurrent.futures import ThreadPoolExecutor
from three_urls import *
T=['TSAI','HSU','HSIEH','KUO']
def q(u,w):
    for _ in range(2):
        r=get(u+'/query',{'f':'json','where':w,'returnCountOnly':'true'},25)
        if 'count' in r: return r['count']
    return 'ERR '+str(r)[:80]
def ny(s):
    r=get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'count(distinct parid) as n','$where':f"boro='4' and (owner like '{s} %' or owner like '{s},%') and year='2026'"},45)
    return int(r[0]['n']) if isinstance(r,list) and r else 'ERR '+str(r)[:80]
J={}
se="('77017','77034','77061','77075','77087','77089','77033','77048','77012','77023','77021','77051','77058','77059','77062','77598','77502','77503','77504','77505','77506','77536','77571')"
with ThreadPoolExecutor(6) as e:
    for s in T:
        J['Lehigh',s]=e.submit(q,LE,f"NAMOWN LIKE '{s} %' OR NAMOWN LIKE '{s},%'")
        J['Orlando homestead',s]=e.submit(q,FL,f"CO_NO=58 AND JV_HMSTD>0 AND (OWN_NAME LIKE '{s} %' OR OWN_NAME LIKE '{s},%')")
        J['SE Houston',s]=e.submit(q,HC,f"owner_name_1 LIKE '{s} %' AND site_zip IN {se}")
        J['Harris',s]=e.submit(q,HC,f"owner_name_1 LIKE '{s} %'")
        J['Queens',s]=e.submit(ny,s)
    O={}
    for (p,s),v in J.items(): O.setdefault(p,[]).append(v.result())
json.dump(O,open('tw.json','w')); print(T); print(O)
D=json.load(open('dre.json'))['county']; print('DRE San Diego',[D['SAN DIEGO'].get(s,0) for s in T],'LA',[D['LOS ANGELES'].get(s,0) for s in T])
import csv; G={r['surname']:int(r['count']) for r in csv.DictReader(open('../sn/gh.csv'))}; print('US',[G.get(s) for s in T])
