from q import *
from concurrent.futures import ThreadPoolExecutor
import re
OWN=re.compile(r'own|taxpayer|billname|bill_name|name1|grantee|buyer',re.I)
def a(q): return q,[(r['title'][:45],r['owner'][:20],r['url']) for r in get('https://www.arcgis.com/sharing/rest/search',{'q':q+' type:"Feature Service"','num':8,'f':'json'},25).get('results',[]) if r.get('url')]
def svc(u):
    r=get(u,{'f':'json'},20); return u,[s['name'] for s in r.get('services',[]) if re.search('parcel|assess|tax|cadas|propert',s['name'],re.I)],r.get('folders',str(r)[:100])
def lay(u):
    r=get(u+'/layers',{'f':'json'},25); return u,[(l['id'],l['name'],[f['name'] for f in (l.get('fields') or []) if OWN.search(f['name'])]) for l in r.get('layers',[])+r.get('tables',[]) if any(OWN.search(f['name']) for f in (l.get('fields') or []))] or str(r)[:120]
with ThreadPoolExecutor(8) as e:
    A=[e.submit(a,q) for q in('DuPage County parcels real estate','Lake County Illinois tax parcels','Oakland County Michigan tax parcels','Washtenaw County parcels','Travis County parcels TCAD owner','Snohomish County parcels owner','Ann Arbor parcels owner')]
    B=[e.submit(svc,u) for u in('https://gis.dupageco.org/arcgis/rest/services','https://maps.lakecountyil.gov/arcgis/rest/services','https://gisservices.oakgov.com/arcgis/rest/services','https://gisappsecure.ewashtenaw.org/arcgis/rest/services','https://gis.traviscountytx.gov/server1/rest/services','https://gis.snoco.org/sis/rest/services','https://services6.arcgis.com/z6WYi9VRHfgwgtyW/arcgis/rest/services')]
    C=[e.submit(lay,u) for u in('https://gis.dupageco.org/arcgis/rest/services/DuPage_County_IL/ParcelsWithRealEstateCC/MapServer','https://gis.snoco.org/sis/rest/services/ArcGISOnline/Parcels/MapServer','https://services6.arcgis.com/z6WYi9VRHfgwgtyW/arcgis/rest/services/Parcels/FeatureServer')]
    for f in A: q,r=f.result(); print('##',q); [print('  ',x) for x in r]
    for f in B+C: print(f.result())
