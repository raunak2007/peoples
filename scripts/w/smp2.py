from src5b import *
C={'FRA':('https://gis.franklincountyohio.gov/hosting/rest/services/ParcelFeatures/Parcel_Features/FeatureServer/0','OWNERNME1','1=1'),
'MON':('https://gis.montcopa.org/arcgis/rest/services/Parcels/Montgomery_County_Parcel_Data/FeatureServer/0','OWN1','1=1'),
'STL':('https://maps.stlouisco.com/hosting/rest/services/Maps/AGS_Parcels/MapServer/0','OWNER_NAME','1=1'),
'POR':('https://www.portlandmaps.com/arcgis/rest/services/Public/Taxlots/MapServer/0','OWNER1',"COUNTY='M'"),
'HEN':('https://gis.hennepin.us/arcgis/rest/services/HennepinData/LAND_PROPERTY/MapServer/1','OWNER_NM','1=1'),
'CUY':('https://gis.cuyahogacounty.gov/server/rest/services/CCFO/Parcel_Fabric_Taxparcels/FeatureServer/0','parcel_owner','1=1'),
'MIA':('https://gisweb.miamidade.gov/arcgis/rest/services/MD_LandInformation/MapServer/24','TRUE_OWNER1','1=1')}
def g(k):
    u,f,b=C[k]; r=get(u,{'f':'json'},25); F=[x['name'] for x in r.get('fields',[])]; o=[k,r.get('maxRecordCount'),[x for x in F if re.search('add|own|pin|parc|city|zip|muni|folio|id$|street|unit|occ|county',x,re.I)][:40]]
    o+=[get(u+'/query',{'f':'json','where':f"{b} AND ({w})",'returnCountOnly':'true'},35).get('count') for w in(f"{f} LIKE 'CHEN %' OR {f} LIKE 'CHEN,%'",f"{f} LIKE 'Chen %'",f"{f} LIKE '% CHEN'",f"{f} LIKE '% CHEN %'")]
    q=get(u+'/query',{'f':'json','where':f"{b} AND {f} LIKE '%CHEN %'",'outFields':'*','returnGeometry':'false','resultRecordCount':3},35); o.append([{a:x['attributes'][a] for a in o[2] if x['attributes'].get(a) not in(None,'',0,' ')} for x in q.get('features',[])][:2] or str(q)[:100]); return o
with ThreadPoolExecutor(7) as e:
    for r in e.map(g,C): print(str(r)[:2100]); print()
