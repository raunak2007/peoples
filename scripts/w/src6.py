from src5b import *
L=['https://a2maps.a2gov.org/a2arcgis/rest/services/AVLDynamic/MapServer','https://services1.arcgis.com/7k5pwykhBf04bSfy/arcgis/rest/services/WashtenawParcels/FeatureServer','https://services.arcgis.com/hVnyNvwbpFFPDV5j/arcgis/rest/services/Parcels_for_Washtenaw_County/FeatureServer','https://services3.arcgis.com/HESxeTbDliKKvec2/arcgis/rest/services/OpenData_ParcelPolygons/FeatureServer','https://utility.arcgis.com/usrsvcs/servers/62c5543223854bfd87a0f0317a08098e/rest/services/OverlayQuery/MapServer']
F=['https://maps.lakecountyil.gov/arcgis/rest/services/'+x for x in('CCAO','GISMapping','EnerGov')]+['https://gisservices.oakgov.com/arcgis/rest/services/Enterprise','https://a2maps.a2gov.org/a2arcgis/rest/services','https://gis.traviscountytx.gov/server1/rest/services/Boundaries_and_Jurisdictions','https://gis.traviscountytx.gov/server1/rest/services/TNR','https://gis.traviscountytx.gov/server1/rest/services/Planning','https://gis.traviscountytx.gov/server1/rest/services/Hosted']
def fold(u): r=get(u,{'f':'json'},20); return u,[(s['name'],s['type']) for s in r.get('services',[])][:40] or str(r)[:100]
with ThreadPoolExecutor(8) as e:
    a=[e.submit(lay,u) for u in L]; b=[e.submit(fold,u) for u in F]
    c=[e.submit(a_,q) for q in('Travis Central Appraisal District parcels','TCAD parcels 2025 Austin','Oakland County MI parcels owner name','Washtenaw parcels 2025','Lake County IL assessment owner parcels','Troy Michigan parcels','Novi Michigan parcels')]
    for f in a+b: print(f.result())
    for f in c: q,r=f.result(); print('##',q); [print('  ',x) for x in r]
