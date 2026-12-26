from src5b import *
C={'DUP':('https://gis.dupageco.org/arcgis/rest/services/DuPage_County_IL/ParcelsWithRealEstateCC/MapServer/0','BILLNAME'),
'LAK':('https://services3.arcgis.com/HESxeTbDliKKvec2/arcgis/rest/services/OpenData_ParcelPolygons/FeatureServer/0','taxpayer_name'),
'SNO':('https://services6.arcgis.com/z6WYi9VRHfgwgtyW/arcgis/rest/services/Parcels/FeatureServer/0','OWNERNAME'),
'AA':('https://a2maps.a2gov.org/a2arcgis/rest/services/AVLDynamic/MapServer/3','OWNNAME1'),
'AT':('https://a2maps.a2gov.org/a2arcgis/rest/services/AVLDynamic/MapServer/4','OWNNAME1'),
'TC1':('https://gis.traviscountytx.gov/server1/rest/services/Boundaries_and_Jurisdictions/TCAD_public/MapServer/0',None),
'TC2':('https://services1.arcgis.com/HGcSYZ5bvjRswoCb/arcgis/rest/services/TCAD_Parcels_Dec_2025/FeatureServer/0',None),
'OAK':('https://gisservices.oakgov.com/arcgis/rest/services/Enterprise/EnterpriseOpenParcelDataMapService/MapServer',None),'W1':('https://services1.arcgis.com/7k5pwykhBf04bSfy/arcgis/rest/services/WashtenawParcels/FeatureServer/0',None)}
def g(k):
    u,f=C[k]; r=get(u,{'f':'json'},25); F=[x['name'] for x in r.get('fields',[])]; o=[k,r.get('maxRecordCount'),F[:75] or [(l['id'],l['name']) for l in r.get('layers',[])] or str(r)[:150]]
    f=f or next((x for x in F if re.search('own.*name|name.*own|^owner',x,re.I) or x.lower()=='py_owner_n'),None)
    if f:
        o.append(f)
        for w in(f"{f} LIKE 'CHEN%'",f"{f} LIKE 'Chen%'",f"{f} LIKE '% CHEN'","1=1"): o.append(get(u+'/query',{'f':'json','where':w,'returnCountOnly':'true'},30).get('count'))
        q=get(u+'/query',{'f':'json','where':f"{f} LIKE 'CHEN%'",'outFields':'*','returnGeometry':'false','resultRecordCount':2},30); o.append([{a:b for a,b in x['attributes'].items() if b not in(None,'',0,' ')} for x in q.get('features',[])][:1])
    return o
with ThreadPoolExecutor(9) as e:
    for r in e.map(g,C): print(str(r)[:3300]); print()
