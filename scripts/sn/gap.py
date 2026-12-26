from q import *
from concurrent.futures import ThreadPoolExecutor
NY='https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/NYS_Tax_Parcels_Public/FeatureServer/1/query'
FL='https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer/0/query'
J=[('NY',c,'ZHENG') for c in('Suffolk','Westchester')]+[('FL',c,'CHEN') for c in(16,23)]
def f(j):
    st,c,s=j
    u,w=(NY,f"COUNTY_NAME='{c}' AND (PRIMARY_OWNER LIKE '{s} %' OR PRIMARY_OWNER LIKE '{s},%')") if st=='NY' else (FL,f"CO_NO={c} AND (OWN_NAME LIKE '{s} %' OR OWN_NAME LIKE '{s},%')")
    return j,get(u,{'f':'json','where':w,'returnCountOnly':'true'},50)
with ThreadPoolExecutor(4) as e: print(*e.map(f,J),sep='\n')
o=json.load(open('own.json')); print('FL',{k:o['FL'].get(k) for k in('16','23')}); print('NY',{k:o['NY'].get(k) for k in('Suffolk','Westchester','Nassau')}); print({k:o['NYC'][k] for k in '12345'})
for st in('CT','NC'): print(st,{s:sum(v.get(s,0) for v in o[st].values()) for s in('ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI')})
print(o['NC'].get('Wake'))
