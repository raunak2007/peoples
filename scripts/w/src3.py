from q import *
import json
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
C='https://maps.clarkcountynv.gov/arcgis/rest/services/'
def cl(s):
    r=get(C+s+'/MapServer/layers',{'f':'json'},25); return s,[(l['id'],l['name'],[f['name'] for f in (l.get('fields') or []) if any(k in f['name'].lower() for k in('own','name','buyer','grant'))]) for l in r.get('layers',[])+r.get('tables',[]) if any(k in f['name'].lower() for f in (l.get('fields') or []) for k in('owner','own1','ownname','own_','buyer','grantee'))]
H='https://services.arcgis.com/tNJpAOha4mODLkXz/arcgis/rest/services/CadastralTables/FeatureServer/5/query'
def hn(s):
    o=set(); k=0
    while True:
        r=get(H,{'f':'json','where':f"own1 LIKE '{s},%' OR own1 LIKE '{s} %'",'outFields':'parid,own1','returnGeometry':'false','resultOffset':k,'resultRecordCount':2000,'orderByFields':'objectid'},40)
        if 'features' not in r: return s,str(r)[:80]
        o|={x['attributes']['parid'] for x in r['features']}; k+=len(r['features'])
        if not r['features'] or not r.get('exceededTransferLimit'): return s,o
B='https://services5.arcgis.com/54falWtcpty3V47Z/arcgis/rest/services/account_data_with_header_NEW/FeatureServer/0/query'
def sc(s):
    r=get(B,{'f':'json','where':f"UPPER(Principal_Owner_Last_Name)='{s}'",'outFields':'Principal_Owner_First_name,Location_Zip_code','returnGeometry':'false','resultRecordCount':2000},40); return s,{((x['attributes']['Principal_Owner_First_name'] or ''),(x['attributes']['Location_Zip_code'] or '')[:5]) for x in r.get('features',[])}
with ThreadPoolExecutor(8) as e:
    a=[e.submit(cl,s) for s in('Assessor/Assessor_Base_Map','Assessor/Layers','Assessor/BOE_Parcels','Assessor/added_current','Assessor/ParcelHistory','Assessor/LandApp','GISMO/AssessorMap','GISMO/AssessorMapv2','GISMO/Address','GISMO/AGParcel','GISMO/BOE_view','GISMO/MapTips','BusinessLicense/BusinessLicenseData','OpenData/Buisness','OpenData/ShortTermRentalData','BusinessLicense/Properties_for_Inspection','BusinessLicense/STR_IneligibleProp_Data')]
    b=[e.submit(hn,s) for s in S]; c=[e.submit(sc,s) for s in S]
    for f in a: print(f.result())
    HD=defaultdict(Counter)
    for f in b:
        s,o=f.result()
        if isinstance(o,str): print('ERR',s,o); continue
        for p in o: HD[p[:2]][s]+=1
    SD=defaultdict(Counter)
    for f in c:
        s,o=f.result()
        for _,z in o: SD[z][s]+=1
json.dump(HD,open('hnl.json','w')); json.dump(SD,open('sacb.json','w'))
print('HNL',{k:sum(v.values()) for k,v in sorted(HD.items())}); print('SAC',{k:sum(v.values()) for k,v in sorted(SD.items())})
