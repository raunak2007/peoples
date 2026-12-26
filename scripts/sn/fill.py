from q import *
from concurrent.futures import ThreadPoolExecutor
def ny(_): 
    u='https://services6.arcgis.com/EbVsqZ18sv1kVJ3k/arcgis/rest/services/NYS_Tax_Parcels_Public/FeatureServer/1/query'
    r=get(u,{'f':'json','where':"PRIMARY_OWNER LIKE 'ZHENG %' OR PRIMARY_OWNER LIKE 'ZHENG,%'",'groupByFieldsForStatistics':'COUNTY_NAME','outStatistics':json.dumps([{'statisticType':'count','onStatisticField':'PRIMARY_OWNER','outStatisticFieldName':'n'}])},55)
    return 'NY ZHENG',sorted([(x['attributes'].get('n'),x['attributes']['COUNTY_NAME']) for x in r.get('features',[])],reverse=True)[:20] or r
def zipq(s):
    r=get('https://data.cityofnewyork.us/resource/8y4t-faws.json',{'$select':'zip_code,count(distinct parid) as n','$where':f"(owner like '{s} %' or owner like '{s},%') and year='2026'",'$group':'zip_code','$order':'n desc','$limit':'60'},55)
    return 'ZIP '+s,{x.get('zip_code'):int(x['n']) for x in r} if isinstance(r,list) else r
def ma(s):
    # fewer rows: Boston-area cities only
    u='https://services1.arcgis.com/hGdibHYSPO59RG1h/arcgis/rest/services/Massachusetts_Property_Tax_Parcels/FeatureServer/0/query'
    o={}
    for c in ('BOSTON','QUINCY','MALDEN'):
        r=get(u,{'f':'json','where':f"CITY='{c}' AND OWNER1 LIKE '{s} %'",'returnCountOnly':'true'},25); o[c]=r.get('count',str(r)[:80])
    return 'MA '+s,o
with ThreadPoolExecutor(8) as ex:
    fs=[ex.submit(ny,0)]+[ex.submit(zipq,s) for s in('ZHENG','ZHANG','LIN','WANG')]+[ex.submit(ma,s) for s in('ZHENG','ZHANG')]
    R=dict(f.result() for f in fs)
json.dump(R,open('fill.json','w'))
print('NY',R['NY ZHENG']);print(R['MA ZHENG'],R['MA ZHANG'])
z=R['ZIP ZHENG']
for k in list(z)[:22]: print(k,[R['ZIP '+s].get(k,0) if isinstance(R['ZIP '+s],dict) else '?' for s in('ZHENG','ZHANG','LIN','WANG')])
