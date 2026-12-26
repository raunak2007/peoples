from q import *
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
U='https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0'
d=get(U,{'f':'json'},30); print(d.get('name'),[f['name'] for f in d.get('fields',[])],str(d)[:200] if 'fields' not in d else '')
def f(s):
    for _ in range(2):
        r=get(U+'/query',{'f':'json','where':f"OWNER1 LIKE '{s} %' OR OWNER1 LIKE '{s},%'",'groupByFieldsForStatistics':'TOWN_ID','outStatistics':json.dumps([{'statisticType':'count','onStatisticField':'OWNER1','outStatisticFieldName':'n'}])},55)
        if 'features' in r: return s,{str(x['attributes']['TOWN_ID']):x['attributes'].get('n',x['attributes'].get('N')) for x in r['features']}
    return s,'ERR '+str(r)[:200]
with ThreadPoolExecutor(5) as e: R=dict(e.map(f,S))
json.dump(R,open('bmn.json','w')); print({s:(sum(v.values()) if isinstance(v,dict) else v) for s,v in R.items()})
