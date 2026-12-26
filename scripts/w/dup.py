import json,sys,csv
from collections import defaultdict
from shapely.geometry import shape
d=json.load(sys.stdin); A=defaultdict(list)
for f in d['features']: g=shape(f['geometry']); p=g.representative_point(); A[f['properties']['shapeName'].strip()].append((round(p.x,2),round(p.y,2),round(g.area,4)))
rows=[r['place_name'] for r in csv.DictReader(open('taxonomy/overlays/convert_regional_subgroups.csv')) if r['iso3']=='USA' and r['place_type']=='admin2']
print({n:v for n,v in A.items() if 'Louis' in n and 'St' in n})
# same-name units within 1.5 degrees of each other, for the listed counties
for r in sorted(set(rows)):
    n=r.split('/')[-1]; v=A.get(n,[])
    c=[(a,b) for i,a in enumerate(v) for b in v[:i] if abs(a[0]-b[0])<1.5 and abs(a[1]-b[1])<1.5]
    if c: print(r,c)
