from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import Counter,defaultdict
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
U='https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer/0/query'
def f(j):
    co,s=j
    r=get(U,{'f':'json','where':f"CO_NO={co} AND (OWN_NAME LIKE '{s} %' OR OWN_NAME LIKE '{s},%')",'groupByFieldsForStatistics':'PHY_ZIPCD','outStatistics':json.dumps([{'statisticType':'count','onStatisticField':'OBJECTID','outStatisticFieldName':'n'}])},50)
    if 'features' not in r: return j,str(r)[:100]
    return j,{str(int(x['attributes']['PHY_ZIPCD'] or 0)):x['attributes']['n'] for x in r['features']}
J=[(c,s) for s in S for c in(58,59,69)]
with ThreadPoolExecutor(6) as e: R=dict(e.map(f,J))
for j,v in R.items():
    if isinstance(v,str): print('ERR',j,v)
json.dump({f'{c}|{s}':v for (c,s),v in R.items()},open('fl.json','w'))
for c in(58,59,69): print(c,[sum(R[c,s].values()) if isinstance(R[c,s],dict) else None for s in S])
