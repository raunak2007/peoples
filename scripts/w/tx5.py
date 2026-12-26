from q import *
u='https://services1.arcgis.com/1mtXwieMId59thmg/arcgis/rest/services/2019_Texas_Parcels_StratMap/FeatureServer'
r=get(u,{'f':'json'},20); print([(l['id'],l['name']) for l in r.get('layers',[])] or str(r)[:200])
for l in r.get('layers',[])[:2]:
    q=get(f"{u}/{l['id']}",{'f':'json'},20); print(q.get('name'),[f['name'] for f in q.get('fields',[])]); print(get(f"{u}/{l['id']}/query",{'f':'json','where':"COUNTY LIKE 'FORT%'",'returnCountOnly':'true'},25))
print(str(get('https://services2.arcgis.com/D4saGHECICkCeoJm/arcgis/rest/services',{'f':'json'},20))[:1500])
