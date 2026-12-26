from q import *
from concurrent.futures import ThreadPoolExecutor
def a(q): return q,[(r['title'][:50],r['owner'][:22],r['url']) for r in get('https://www.arcgis.com/sharing/rest/search',{'q':q+' type:"Feature Service"','num':8,'f':'json'},30).get('results',[]) if r.get('url')]
def lay(u): r=get(u,{'f':'json'},25); return u,r.get('name'),r.get('maxRecordCount'),[f['name'] for f in r.get('fields',[])][:50] or str(r)[:300]
with ThreadPoolExecutor(6) as e:
    A=[e.submit(a,q) for q in('Maricopa County parcels owner assessor','Fort Bend County parcels owner FBCAD','Fairfax County parcels owner real estate','Texas parcels owner StratMap','Fairfax County real estate assessment owner')]
    B=[e.submit(lay,u) for u in('https://gis.mcassessor.maricopa.gov/arcgis/rest/services/Parcels/MapServer/0','https://gis.mcassessor.maricopa.gov/arcgis/rest/services/MaricopaDynamicQueryService/MapServer/3','https://feature.stratmap.tnris.org/arcgis/rest/services/Parcels/stratmap_land_parcels_48_most_recent/MapServer/0')]
    for f in A: q,r=f.result(); print('##',q); [print('  ',x) for x in r]
    for f in B: print(f.result())
