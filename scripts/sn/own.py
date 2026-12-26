from q import *
from concurrent.futures import ThreadPoolExecutor
from collections import defaultdict
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
A={'NY':('https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/NYS_Tax_Parcels_Public/FeatureServer/1','PRIMARY_OWNER','COUNTY_NAME'),
'FL':('https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer/0','OWN_NAME','CO_NO'),
'CT':('https://services3.arcgis.com/3FL1kr7L4LvwA2Kb/arcgis/rest/services/Connecticut_CAMA_and_Parcel_Layer_2025/FeatureServer/0','Owner','Town_Name'),
'NC':('https://services.nconemap.gov/secure/rest/services/NC1Map_Parcels/FeatureServer/0','ownname','cntyname'),
'MA':('https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0','OWNER1','CITY')}
def job(j):
    st,s=j
    if st=='NYC':
        r=get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'boro,count(distinct parid) as n','$where':f"(owner like '{s} %' or owner like '{s},%') and year='2026'",'$group':'boro'},45)
        return j,({x['boro']:int(x['n']) for x in r} if isinstance(r,list) else r)
    u,o,c=A[st]
    r=get(u+'/query',{'f':'json','where':f"{o} LIKE '{s} %' OR {o} LIKE '{s},%'",'groupByFieldsForStatistics':c,'outStatistics':json.dumps([{'statisticType':'count','onStatisticField':o,'outStatisticFieldName':'n'}])},45)
    if 'features' not in r: return j,{'err':str(r)[:150]}
    return j,{x['attributes'][c]:x['attributes'].get('n',x['attributes'].get('N')) for x in r['features']}
def lane(st): return [job((st,s)) for s in S]
D=defaultdict(lambda:defaultdict(dict))
with ThreadPoolExecutor(6) as ex:
    for res in ex.map(lane,['NYC',*A]):
        for (st,s),d in res:
            if 'err' in d: print('ERR',st,s,d['err']);continue
            for p,n in d.items(): D[st][str(p)][s]=n
json.dump(D,open('own.json','w'))
for st in D:
    print('##',st, {s:sum(v.get(s,0) for v in D[st].values()) for s in S})
    for p,v in sorted(D[st].items(),key=lambda x:-sum(x[1].values()))[:14]:
        print('  ',p,sum(v.values()),[v.get(s,0) for s in S],'Zheng/Zhang=%.2f'%(v.get('ZHENG',0)/max(1,v.get('ZHANG',0))))
