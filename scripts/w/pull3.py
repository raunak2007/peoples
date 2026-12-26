from q import *
import json,re,sys
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
OT=set('CHAN WONG LEE LAM LEUNG CHEUNG HO NG YU WU YANG MA CHENG CHOW KIM NGUYEN'.split())
# url, owner, id, mail address, site address, zip, page size, order, base filter
L={'FRA':('https://gis.franklincountyohio.gov/hosting/rest/services/ParcelFeatures/Parcel_Features/FeatureServer/0','OWNERNME1','PARCELID','PSTLADDRES','SITEADDRESS','ZIPCD',3000,'L','1=1'),
'MON':('https://gis.montcopa.org/arcgis/rest/services/Parcels/Montgomery_County_Parcel_Data/FeatureServer/0','OWN1','TAXPIN','ADDR1','LOCATION1','Muni_Name',2000,'L','1=1'),
'STL':('https://maps.stlouisco.com/hosting/rest/services/Maps/AGS_Parcels/MapServer/0','OWNER_NAME','OBJECTID','OWN_ADD','PROP_ADD','PROP_ZIP',6000,'L','1=1'),
'POR':('https://www.portlandmaps.com/arcgis/rest/services/Public/Taxlots/MapServer/0','OWNER1','PROPERTYID','OWNERADDR','SITEADDR','SITEZIP',4000,'L',"COUNTY='M'"),
'HEN':('https://gis.hennepin.us/arcgis/rest/services/HennepinData/LAND_PROPERTY/MapServer/1','OWNER_NM','PID','TAXPAYER_NM_1','STREET_NM','ZIP_CD',2000,'F','1=1'),
'CUY':('https://gis.cuyahogacounty.gov/server/rest/services/CCFO/Parcel_Fabric_Taxparcels/FeatureServer/0','parcel_owner','parcelpin','mail_addr_street','par_addr_all','parcel_zip',5000,'L','1=1'),
'MIA':('https://gisweb.miamidade.gov/arcgis/rest/services/MD_LandInformation/MapServer/24','TRUE_OWNER1','FOLIO','TRUE_MAILING_ADDR1','TRUE_SITE_ADDR','TRUE_SITE_ZIP_CODE',1000,'F','1=1')}
def f(j):
    k,s=j; u,n,i,m,p,z,g,o,b=L[k]; q=0;R=[]; U=f'UPPER({n})'
    w=f"{U} LIKE '{s} %' OR {U} LIKE '{s},%'" if o=='L' else f"{U} LIKE '% {s}' OR {U} LIKE '% {s} %'"
    fl=','.join(dict.fromkeys((n,i,m,p,z)))+(',HOUSE_NO,TAXPAYER_NM_2' if k=='HEN' else '')
    while True:
        for _ in range(2):
            r=get(u+'/query',{'f':'json','where':f"{b} AND ({w})",'outFields':fl,'returnGeometry':'false','resultOffset':q,'resultRecordCount':g,'orderByFields':'ObjectID' if k=='CUY' else 'OBJECTID'},45)
            if 'features' in r: break
        else: return k,s,None,str(r)[:110]
        R+=[x['attributes'] for x in r['features']]; q+=g
        if len(r['features'])<g: return k,s,R,''
def hit(name,s,o):
    a=re.sub(r'[^A-Z&, ]',' ',name.upper())
    if re.search(r'\b(LLC|INC|CORP|LTD|LP|CO|INVESTMENTS?|PROPERTIES)\b',a): return False
    if o=='L': return re.split(r'[ ,]+',a.strip())[0]==s
    t=[x for x in re.split(r'&| AND |/',a)[0].split() if x not in('TR','TRS','TRUST','JR','LE','H','W','ETAL','ET','AL','TRUSTEE')]
    return len(t)>1 and t[-1]==s and t[0] not in OT
cl=lambda a:re.sub(r'\W+',' ',str(a or '').upper()).split()
K=[k for k in L if len(sys.argv)<2 or k in sys.argv[1:]]; D={k:dict(A=defaultdict(Counter),O=defaultdict(Counter)) for k in K}; E={}
with ThreadPoolExecutor(10) as e:
    for k,s,R,m in e.map(f,[(k,s) for s in S for k in K]):
        if R is None: print('ERR',k,s,m); continue
        u,n,i,a,p,z,g,o,b=L[k]
        for x in {r[i]:r for r in R}.values():
            if not hit(x[n] or '',s,o): continue
            t=str(x[z] or '?').strip()[:5 if k!='MON' else 40]; D[k]['A'][t][s]+=1; M,P=cl(x[a]),cl(x[p])
            if k=='HEN': P=cl(x.get('HOUSE_NO'))+P; M=M if M and M[0].isdigit() else cl(x.get('TAXPAYER_NM_2'))
            E.setdefault(k,(x[n],M,P))
            if len(P)>1 and M[:2]==P[:2]: D[k]['O'][t][s]+=1
for k in K: json.dump(D[k],open(f'p3_{k}.json','w'))
T=lambda d:sum(sum(c.values()) for c in d.values())
for k in K: print(k,T(D[k]['A']),T(D[k]['O']),E.get(k),{t:sum(c.values()) for t,c in sorted(D[k]['O'].items(),key=lambda x:-sum(x[1].values()))[:10]})
