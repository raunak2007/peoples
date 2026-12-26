from q import *
from concurrent.futures import ThreadPoolExecutor
C='https://maps.clarkcountynv.gov/arcgis/rest/services'
def fl(u):
    r=get(u,{'f':'json'},20); s=get(u+'/query',{'f':'json','where':'1=1','outFields':'*','resultRecordCount':2,'returnGeometry':'false'},25); n=get(u+'/query',{'f':'json','where':'1=1','returnCountOnly':'true'},25)
    return 'L',u[-60:],r.get('name'),n.get('count'),[f['name'] for f in r.get('fields',[])][:45],[x['attributes'] for x in s.get('features',[])][:1]
def fo(f): r=get(f'{C}/{f}',{'f':'json'},20); return 'F',f,[(x['name'],x['type']) for x in r.get('services',[])]
with ThreadPoolExecutor(6) as e:
    A=[e.submit(fl,u) for u in('https://services.arcgis.com/tNJpAOha4mODLkXz/arcgis/rest/services/CadastralTables/FeatureServer/5','https://services.arcgis.com/tNJpAOha4mODLkXz/arcgis/rest/services/CadastralTables/FeatureServer/6','https://services5.arcgis.com/54falWtcpty3V47Z/arcgis/rest/services/account_data_with_header_NEW/FeatureServer/0','https://services1.arcgis.com/F1v0ufATbBQScMtY/arcgis/rest/services/Business_Licenses_OpenData/FeatureServer/0')]
    B=[e.submit(fo,f) for f in('Assessor','BusinessLicense','GISMO','OpenData','Hosted','RPM')]
    for f in A+B: print(f.result())
