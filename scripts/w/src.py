from q import *
from concurrent.futures import ThreadPoolExecutor
def a(q): return q,[(r['title'][:50],r['owner'][:22],r['url']) for r in get('https://www.arcgis.com/sharing/rest/search',{'q':q+' type:"Feature Service"','num':12,'f':'json'},30).get('results',[]) if r.get('url')]
def s(x): d,q=x; r=get('https://api.us.socrata.com/api/catalog/v1',{'domains':d,'search_context':d,'q':q,'limit':6},30); return x,[(y['resource']['id'],y['resource']['name'][:60],[f for f in y['resource']['columns_field_name'] if any(k in f for k in('name','owner','zip'))][:8]) for y in r.get('results',[])]
def l(u): r=get(u,{'f':'json'},20); return u,[x['name'] for x in r.get('services',[]) if any(k in x['name'].lower() for k in('parcel','owner','assess','tmk','tax'))] or str(r)[:150],r.get('folders')
with ThreadPoolExecutor(6) as e:
    A=[e.submit(a,q) for q in('Clark County Nevada parcels owner','Las Vegas parcels owner name','Honolulu parcels owner TMK','Oahu property owner','Sacramento parcels owner','Las Vegas business licenses','Sacramento business operation tax','Henderson parcels owner')]
    B=[e.submit(s,x) for x in(('data.honolulu.gov','property owner'),('data.honolulu.gov','building permits owner'),('opendata.hawaii.gov','professional license'),('data.hawaii.gov','license name'))]
    C=[e.submit(l,u) for u in('https://maps.clarkcountynv.gov/arcgis/rest/services','https://gisgate.co.clark.nv.us/arcgis/rest/services','https://geodata.hawaii.gov/arcgis/rest/services/ParcelsZoning','https://mapservices.gis.saccounty.net/arcgis/rest/services','https://services.arcgis.com/tNJpAOha4mODLkXz/arcgis/rest/services')]
    for f in A+B+C: r=f.result(); print('##',r[0]); [print('  ',x) for x in (r[1] if isinstance(r[1],list) else [r[1]])]; len(r)>2 and print('  folders',r[2])
