from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
H='https://services.arcgis.com/su8ic9KbA7PYVxPS/arcgis/rest/services/Harris_County_Parcels/FeatureServer/1/query'
def f(s):
    for _ in range(2):
        r=get(H,{'f':'json','where':f"owner_name_1 LIKE '{s} %'",'groupByFieldsForStatistics':'site_zip','outStatistics':json.dumps([{'statisticType':'count','onStatisticField':'OBJECTID','outStatisticFieldName':'n'}])},25)
        if 'features' in r: return s,{str(x['attributes']['site_zip'])[:5]:x['attributes']['n'] for x in r['features']}
    return s,str(r)[:150]
with ThreadPoolExecutor(4) as e: R=dict(e.map(f,S))
json.dump(R,open('hc.json','w'))
print('HARRIS',[sum(R[s].values()) if isinstance(R[s],dict) else R[s] for s in S])
if all(isinstance(v,dict) for v in R.values()):
    z=sorted({k for v in R.values() for k in v},key=lambda k:-sum(R[s].get(k,0) for s in S))
    for k in z[:45]: v=[R[s].get(k,0) for s in S]; print(k,sum(v),v,'Z/Zh %.2f'%(v[0]/max(1,v[1])))
