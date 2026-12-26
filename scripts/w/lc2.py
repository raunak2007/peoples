from q import *
import time
from concurrent.futures import ThreadPoolExecutor
B='https://arcgisserver.digital.mass.gov/arcgisserver/rest/services/AGOL/MassachusettsPropertyTaxParcels/MapServer/4/query'
S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
def w(s):
    r=get(B,{'f':'json','where':f"TOWN_ID=317 AND (UPPER(OWNER1) LIKE '{s} %' OR UPPER(OWNER1) LIKE '{s},%')",'returnCountOnly':'true'},40); return s,r.get('count',str(r)[:60])
T='243 40 244 336 220 266 50 285 307 46 189 73 199 317 335 165 176 93 274 49 207 155'.split()
def l(t):
    r=get(B,{'f':'json','where':f"TOWN_ID={t} AND (UPPER(OWNER1) LIKE '% CHEN' OR UPPER(OWNER1) LIKE 'CHEN %' OR UPPER(OWNER1) LIKE 'CHEN,%' OR UPPER(OWNER1) LIKE '% CHEN %')",'outFields':'OWNER1','returnGeometry':'false','resultRecordCount':'2000'},45)
    if 'features' not in r: return t,str(r)[:60]
    n=[x['attributes']['OWNER1'].upper() for x in r['features']]; f=sum(x.startswith(('CHEN ','CHEN,')) for x in n); return t,(f,len(n)-f)
def s0(_): return 'rand',[x['attributes']['OWNER1'][:0] or ('comma' if ',' in (x['attributes']['OWNER1'] or '') else 'plain') for x in get(B,{'f':'json','where':'TOWN_ID=244','outFields':'OWNER1','returnGeometry':'false','resultRecordCount':'12'},40).get('features',[])]
t0=time.time()
with ThreadPoolExecutor(6) as e: a=[e.submit(w,s) for s in S]; b=[e.submit(l,t) for t in T]; c=e.submit(s0,0); W=dict(x.result() for x in a); print('Wellesley',W); print('CHEN first / elsewhere',dict(x.result() for x in b)); print(c.result())
json.dump(W,open('well.json','w')); print(round(time.time()-t0),'s')
