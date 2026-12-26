from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
import time
from three_urls import *
X=['XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO']; S8=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
NY='https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/NYS_Tax_Parcels_Public/FeatureServer/1'
CT='https://services3.arcgis.com/3FL1kr7L4LvwA2Kb/arcgis/rest/services/Connecticut_CAMA_and_Parcel_Layer_2025/FeatureServer/0'
NC='https://services.nconemap.gov/secure/rest/services/NC1Map_Parcels/FeatureServer/0'
def q(u,o,s,extra,g):
    r={}
    for _ in range(3):
        r=get(u+'/query',{'f':'json','where':f"({o} LIKE '{s} %' OR {o} LIKE '{s},%')"+extra,'groupByFieldsForStatistics':g,'outStatistics':json.dumps([{'statisticType':'count','onStatisticField':o,'outStatisticFieldName':'n'}])},40)
        if 'features' in r: return {str(x['attributes'][g]):x['attributes'].get('n',x['attributes'].get('N')) for x in r['features']}
    return 'ERR '+str(r)[:100]
def nyc(s):
    for _ in range(2):
        r=get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'boro,count(distinct parid) as n','$where':f"(owner like '{s} %' or owner like '{s},%') and year='2026'",'$group':'boro'},45)
        if isinstance(r,list): return {x['boro']:int(x['n']) for x in r}
    return 'ERR '+str(r)[:100]
def phl(s):
    r=get('https://phl.carto.com/api/v2/sql',{'q':f"select count(*) n from opa_properties_public where owner_1 like '{s} %'"},40)
    return {'phl':r['rows'][0]['n']} if 'rows' in r else 'ERR '+str(r)[:100]
J={}
for s in X:
    J['nyc',s]=(nyc,(s,)); J['phl',s]=(phl,(s,))
    for c in('Suffolk','Westchester'): J['ny'+c,s]=(q,(NY,'PRIMARY_OWNER',s,f" AND COUNTY_NAME='{c}'",'COUNTY_NAME'))
    J['wake',s]=(q,(NC,'ownname',s," AND cntyname='Wake'",'cntyname'))
    for c in(16,58): J[f'fl{c}',s]=(q,(FL,'OWN_NAME',s,f' AND CO_NO={c}'+(' AND JV_HMSTD>0' if c==58 else ''),'CO_NO'))
    J['lehigh',s]=(q,(LE,'NAMOWN',s,'','DIST')); J['harris',s]=(q,(HC,'owner_name_1',s,'','CONDO_FLAG'))
for s in S8+X: J['ct',s]=(q,(CT,'Owner',s,'','Town_Name'))
hosts=defaultdict(list)
for k,v in J.items(): hosts[k[0]].append((k,v))
R={}
def lane(L): return [(k,f(*a)) for k,(f,a) in L]
with ThreadPoolExecutor(10) as e:
    for r in e.map(lane,hosts.values()): R.update(r)
json.dump({'|'.join(k):v for k,v in R.items()},open('more.json','w'))
for k,v in R.items():
    if isinstance(v,str): print(k,v)
for h in hosts:
    if h=='nyc':
        for b in '12345': print('nyc',b,[R[h,s].get(b,0) if isinstance(R[h,s],dict) else None for s in X])
    else: print(h,[sum(R[h,s].values()) if isinstance(R[h,s],dict) else None for s in ((S8+X) if h=='ct' else X)])
