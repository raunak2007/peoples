import sys,re,json; sys.argv=['x']
src=open('pull3.py').read().split("\nK=[k for")[0]; exec(src)
from shapely.geometry import Polygon,Point,shape
from shapely.ops import unary_union
r=get('https://tigerweb.geo.census.gov/arcgis/rest/services/TIGERweb/PUMA_TAD_TAZ_UGA_ZCTA/MapServer/0/query',{'f':'geojson','where':"STATE='29' AND PUMA IN ('01902','01903','01904','01905','01906','01907','01908')",'outFields':'PUMA,NAME','outSR':4326},60)
PG={x['properties']['PUMA']:shape(x['geometry']).buffer(0) for x in r['features']}; print({x['properties']['PUMA']:x['properties']['NAME'] for x in r['features']})
u=L['STL'][0]+'/query'
def g(s):
    q=0;R=[]
    while True:
        r=get(u,{'f':'json','where':f"UPPER(OWNER_NAME) LIKE '{s} %' OR UPPER(OWNER_NAME) LIKE '{s},%'",'outFields':'OBJECTID,OWNER_NAME,OWN_ADD,PROP_ADD,PROP_ZIP','outSR':4326,'geometryPrecision':5,'returnGeometry':'true','orderByFields':'OBJECTID','resultOffset':q,'resultRecordCount':1000},60)
        if 'features' not in r: return s,None,str(r)[:100]
        R+=r['features']; q+=1000
        if len(r['features'])<1000: return s,R,''
C=defaultdict(Counter); Z=defaultdict(Counter); n=0
with ThreadPoolExecutor(6) as e:
    for s,R,m in e.map(g,S):
        if R is None: print('ERR',s,m); continue
        for x in {y['attributes']['OBJECTID']:y for y in R}.values():
            a=x['attributes']; M,P=cl(a['OWN_ADD']),cl(a['PROP_ADD'])
            if not hit(a['OWNER_NAME'] or '',s,'L') or len(P)<2 or M[:2]!=P[:2]: continue
            n+=1; ring=(x.get('geometry') or {}).get('rings'); 
            if not ring: C['none'][s]+=1; continue
            p=Polygon(ring[0]).buffer(0).representative_point(); k=next((k for k,v in PG.items() if v.contains(p)),'out'); C[k][s]+=1; Z[a['PROP_ZIP']][k[-2:]]+=1
print(n,{k:sum(c.values()) for k,c in C.items()}); print({z:dict(c) for z,c in Z.items() if sum(c.values())>14}); json.dump(C,open('stl_puma.json','w'))
