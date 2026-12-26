import os,time; os.environ['OGR_GEOJSON_MAX_OBJ_SIZE']='0'
import csv,geopandas as gpd
t=time.time(); D='./ca/full/'
a=gpd.read_file(D+'a1.geojson'); b=gpd.read_file(D+'a2.geojson'); print('read',round(time.time()-t))
rp=b.representative_point(); nm=b.shapeName.astype(str).str.strip(); P={}
for n in a.shapeName:
    try: P[n]=a[a.shapeName==n].geometry.union_all(); P[n]=rp.within(P[n])
    except Exception as e: print('FAIL',n,str(e)[:80])
print('invalid full',list(a.shapeName[~a.is_valid]))
seen=set()
for r in csv.DictReader(open('~/oss/peoples/taxonomy/overlays/convert_han_abroad.csv')):
    if r['iso3']=='CAN' and r['place_type']=='admin2':
        p,q=r['place_name'].split('/',1)
        if p not in P: continue
        k=set(b.index[(nm==q)&P[p]]); seen|=k
        if len(k)!=1: print('NAME',r['place_name'],len(k))
print('matched',len(seen),'of',len(b),round(time.time()-t))
