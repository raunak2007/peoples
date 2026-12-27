import pandas as pd,json,subprocess
from concurrent.futures import ThreadPoolExecutor
e=pd.read_csv('dl/EF2023A/ef2023a.csv',encoding='latin1'); e.columns=e.columns.str.strip().str.upper()
h=pd.read_csv('dl/HD2023/HD2023.csv',encoding='latin1',low_memory=False); h.columns=[c.replace('ï»¿','').replace('\ufeff','').strip().upper() for c in h.columns]
u=e[e.EFALEVEL==2][['UNITID','EFTOTLT','EFASIAT','EFNRALT','EF2MORT']] # all undergrads
h=h[['UNITID','INSTNM','STABBR','LATITUDE','LONGITUD','CONTROL','ICLEVEL','COUNTYCD']]
c=u.merge(h,on='UNITID'); c['asp']=100*c.EFASIAT/c.EFTOTLT; c.to_pickle('ipeds.pkl')
q=c[(c.ICLEVEL==1)&(c.EFTOTLT>=4000)&(c.asp>=14)|((c.ICLEVEL==1)&(c.EFTOTLT>=1000)&(c.asp>=20))].sort_values('asp',ascending=False)
near=c[c.EFTOTLT>=300]
def pu(r):
    for _ in range(3):
        try:
            o=subprocess.run(['curl','-sS','-m','20','-G','https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/PUMA_TAD_TAZ_UGA_ZCTA/MapServer/0/query','-d',f'geometry={r.LONGITUD},{r.LATITUDE}&geometryType=esriGeometryPoint&inSR=4326&spatialRel=esriSpatialRelIntersects&outFields=GEOID&returnGeometry=false&f=json'],capture_output=True,text=True).stdout
            return int(json.loads(o)['features'][0]['attributes']['GEOID'])
        except Exception: pass
st=set(q.STABBR); n=near[near.STABBR.isin(st)]
cc=set(q.COUNTYCD); n=n[n.COUNTYCD.isin(cc)]; print(len(q),len(n))
with ThreadPoolExecutor(8) as ex: n=n.assign(k=list(ex.map(pu,n.itertuples())))
n.to_pickle('near.pkl'); print(n.k.isna().sum())
q=q.merge(n[['UNITID','k']],on='UNITID'); q['shr']=[100*r.EFTOTLT/n[n.k==r.k].EFTOTLT.sum() for r in q.itertuples()]; q['shc']=[100*r.EFTOTLT/n[(n.k==r.k)&((n.CONTROL==1)==(r.CONTROL==1))].EFTOTLT.sum() for r in q.itertuples()]
q.to_pickle('q.pkl'); print(q[['INSTNM','EFTOTLT','asp','k','shr','shc','CONTROL']].round(0).to_string())
