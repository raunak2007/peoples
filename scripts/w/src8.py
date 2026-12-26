from src5b import *
F={'https://gis.franklincountyohio.gov/hosting/rest/services':['ParcelFeatures','RealEstate','Hosted'],'https://gis.montcopa.org/arcgis/rest/services':['Parcels','IAS','Hosted','Land_Use'],'https://maps.stlouisco.com/hosting/rest/services':['Maps','OpenData','Hosted'],'https://gis.hennepin.us/arcgis/rest/services':['HennepinData','Maps'],'https://gisweb.miamidade.gov/arcgis/rest/services':['']}
def g(j):
    b,f=j; r=get(f'{b}/{f}',{'f':'json'},20); return [f"{b}/{s['name']}/{s['type']}" for s in r.get('services',[]) if s['type'] in('MapServer','FeatureServer') and re.search('parcel|own|tax|assess|real|propert|land|cadas',s['name'],re.I)]
with ThreadPoolExecutor(8) as e:
    U=sum(e.map(g,[(b,f) for b,fs in F.items() for f in fs]),[]); U=[u for u in U if not(u.endswith('MapServer') and u.replace('MapServer','FeatureServer') in U)]; print(len(U))
    X=['https://arcgis.metc.state.mn.us/ds1/rest/services/GISParcels/Parcels2023Hennepin/FeatureServer','https://arcgis.metc.state.mn.us/ds1/rest/services/GISParcels/Parcels2025Hennepin/FeatureServer','https://www.portlandmaps.com/arcgis/rest/services/Public/Taxlots/MapServer','https://services9.arcgis.com/Gh9awoU677aKree0/arcgis/rest/services/Florida_Statewide_Cadastral/FeatureServer']
    for u,r in e.map(lay,U[:60]+X): isinstance(r,list) and print(u,[(a,n,o[:6]) for a,n,o in r[:4]])
print(str(get('https://data.oregon.gov/resource/tckn-sxa6.json',{'$limit':2,'last_name':'CHEN'},25))[:900]); print(get('https://data.oregon.gov/resource/tckn-sxa6.json',{'$select':'count(*)','$where':"upper(last_name)='CHEN'"},30))
