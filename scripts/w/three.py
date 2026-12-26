from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
FL='https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer/0'
LE='https://services1.arcgis.com/XWDNR4PQlDQwrRCL/arcgis/rest/services/ATestParcel/FeatureServer/0'
AL='https://services1.arcgis.com/WUqVDRuvIiIiH2Pl/arcgis/rest/services/Tax_Parcels_Assessed_2022/FeatureServer/0'
HC='https://services.arcgis.com/su8ic9KbA7PYVxPS/arcgis/rest/services/Harris_County_Parcels/FeatureServer/1'
def q(u,w,g,o='OBJECTID'):
    r={}
    for _ in range(2):
        r=get(u+'/query',{'f':'json','where':w,'groupByFieldsForStatistics':g,'outStatistics':json.dumps([{'statisticType':'count','onStatisticField':o,'outStatisticFieldName':'n'}])},28)
        if 'features' in r: return {str(x['attributes'][g]):x['attributes']['n'] for x in r['features']}
    return 'ERR '+str(r)[:120]
J={}
for s in S:
    J['fl58h',s]=(FL,f"CO_NO=58 AND JV_HMSTD>0 AND (OWN_NAME LIKE '{s} %' OR OWN_NAME LIKE '{s},%')",'PHY_ZIPCD')
    J['fl58LIUfix' if s!='LIU' else 'fl58',s]=(FL,f"CO_NO=58 AND (OWN_NAME LIKE '{s} %' OR OWN_NAME LIKE '{s},%')",'PHY_ZIPCD') if s=='LIU' else None
    J['lehigh',s]=(LE,f"NAMOWN LIKE '{s} %' OR NAMOWN LIKE '{s},%'",'DIST')
    J['allen',s]=(AL,f"NAMOWN LIKE '{s} %' OR NAMOWN LIKE '{s},%'",'ZIP')
    J['hc_occ',s]=(HC,f"owner_name_1 LIKE '{s} %' AND mail_zip=site_zip",'site_zip')
J={k:v for k,v in J.items() if v}
with ThreadPoolExecutor(6) as e: R=dict(zip(J,e.map(lambda a:q(*a),J.values())))
for k,v in R.items():
    if isinstance(v,str): print(k,v)
json.dump({'|'.join(k):v for k,v in R.items()},open('three.json','w'))
for t in('fl58h','lehigh','allen','hc_occ'): print(t,[sum(R[t,s].values()) if isinstance(R[t,s],dict) else None for s in S])
print('fl58 LIU',sum(R['fl58','LIU'].values()) if isinstance(R['fl58','LIU'],dict) else R['fl58','LIU'])
D=sorted({k for s in S if isinstance(R['lehigh',s],dict) for k in R['lehigh',s]})
for d in D: print('lehigh dist',d,[R['lehigh',s].get(d,0) if isinstance(R['lehigh',s],dict) else None for s in S])
