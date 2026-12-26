from q import *
from concurrent.futures import ThreadPoolExecutor
U=['https://services1.arcgis.com/0DMNBNaacQNEfN4H/arcgis/rest/services/gisdb_gis_epp_parcels_full/FeatureServer/0','https://services.arcgis.com/1kuuRiUAOfF5pwAn/arcgis/rest/services/SDPARCELS/FeatureServer/0','https://services8.arcgis.com/J9lw6cHYdxcsRYgI/arcgis/rest/services/PARCELS_20241115/FeatureServer/0','https://services1.arcgis.com/rvD4Y1nm1VbVDxJv/arcgis/rest/services/FPA_parcels_owner/FeatureServer/0','https://services7.arcgis.com/RLQtED7qlYHuT1ha/arcgis/rest/services/Parcels_Addresses/FeatureServer/0']
def f(u):
    d=get(u,{'f':'json'},20); n=[x['name'] for x in d.get('fields',[])]
    return u.split('/')[-3],[x for x in n if 'OWN' in x.upper() or 'NAME' in x.upper()] if n else str(d)[:120],get(u+'/query',{'f':'json','where':'1=1','returnCountOnly':'true'},20)
def wp(_):
    r=get('https://data.wprdc.org/api/3/action/datastore_search',{'resource_id':'65855e14-549e-4992-b5be-d629afc676fa','limit':0},20)
    return 'WPRDC',[x['id'] for x in r.get('result',{}).get('fields',[]) if 'OWN' in x['id'].upper()]
with ThreadPoolExecutor(6) as e:
    a=e.submit(wp,0)
    for x in e.map(f,U): print(x)
    print(a.result())
