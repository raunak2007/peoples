from q import *
import json,re,sys
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
M='https://gis.mcassessor.maricopa.gov/arcgis/rest/services/Parcels/MapServer/0/query'
def az(s):
    k=0; R=[]
    while True:
        r=get(M,{'f':'json','where':f"OWNER_NAME LIKE '{s} %' OR OWNER_NAME LIKE '{s},%' OR OWNER_NAME LIKE '{s}/%'",'outFields':'APN,OWNER_NAME,MAIL_ADDR1,PHYSICAL_ADDRESS,PHYSICAL_STREET_NUM,PHYSICAL_STREET_NAME,PHYSICAL_CITY,PHYSICAL_ZIP','returnGeometry':'false','resultOffset':k,'resultRecordCount':1000,'orderByFields':'OBJECTID'},45)
        if 'features' not in r: return s,None,str(r)[:120]
        R+=[x['attributes'] for x in r['features']]; k+=1000
        if len(r['features'])<1000: return s,R,''
A,O=defaultdict(Counter),defaultdict(Counter)
with ThreadPoolExecutor(6) as e:
    for s,R,m in e.map(az,S):
        if R is None: print('ERR',s,m); continue
        if s=='CHEN': print(R[:2])
        for x in {r['APN']:r for r in R}.values():
            c=(x['PHYSICAL_CITY'] or '?').strip(); A[c][s]+=1
            if x['PHYSICAL_STREET_NUM'] and (x['MAIL_ADDR1'] or '').strip().startswith(str(x['PHYSICAL_STREET_NUM']).strip()+' '): O[c][s]+=1
json.dump(dict(A=A,O=O),open('az.json','w')); print('AZ',{k:(sum(v.values()),sum(O[k].values())) for k,v in sorted(A.items(),key=lambda x:-sum(x[1].values()))[:22]})
