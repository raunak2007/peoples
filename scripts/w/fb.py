from q import *
from concurrent.futures import ThreadPoolExecutor
B='https://services2.arcgis.com/D4saGHECICkCeoJm/ArcGIS/rest/services'
N=[s['name'] for s in get(B,{'f':'json'},20)['services']]; print(N)
def f(n):
    r=get(f'{B}/{n}/FeatureServer/layers',{'f':'json'},25); return n,[(l['id'],l['name'],[x['name'] for x in l['fields']][:40]) for l in r.get('layers',[])+r.get('tables',[]) if any('own' in x['name'].lower() for x in l.get('fields') or [])]
with ThreadPoolExecutor(6) as e: print([x for x in e.map(f,N) if x[1]])
