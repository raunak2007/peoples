import json
from reg import *
mp=json.load(open('../us3/map.json')); ar={f['properties']['shapeID']:shape(f['geometry']).area for f in json.load(open('gb_USA.json'))['features']}
gz_=gz('g41_USA.zip',True); ga={a:(s.area,b) for a,b,c,s in gz_}
D=defaultdict(list)
for s,v in mp.items(): D[v[0]].append(s)
nm=json.load(open('../reddy/den.json'))['name']; city={(k[:2],v[:-5]):k for k,v in nm.items() if v.endswith(' city')}
for k,ss in D.items():
    if len(ss)<2: continue
    ss.sort(key=lambda s:-ar[s])
    base=nm[k].replace(' County','').replace(' city',''); c=city.get((k[:2],base))
    if k in('51059','24005'): 
        for s in ss: print(k,c,mp[s],round(ar[s],4),ga[mp[s][1]])
        print([(a,b,round(s.area,4)) for a,b,cc,s in gz_ if b in('Fairfax','Baltimore','FairfaxCity','BaltimoreCity')])
    for s in ss[1:]:
        if c: mp[s]=[c,mp[s][1],base+' city',mp[s][3]]
        else: mp[s][0]='x'+k
D=defaultdict(int)
for v in mp.values(): D[v[0]]+=1
print([k for k,n in D.items() if n>1]); json.dump(mp,open('../us3/map.json','w'))
