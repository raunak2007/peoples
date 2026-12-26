import csv,json
from collections import defaultdict,Counter
T={}
for l in open('b.dat'):
    if l.startswith('795'):
        f=l.rstrip('\n').split('|'); T[f[0].split('US')[1]]=(float(f[131]),max(float(f[132]),0))
pc=defaultdict(Counter)
for r in csv.DictReader(open('tp.txt',encoding='utf-8-sig')): pc[r['STATEFP']+r['PUMA5CE']][r['STATEFP']+r['COUNTYFP']]+=1
nm={}; Z={}
for r in csv.DictReader(open('zc.txt',encoding='utf-8-sig'),delimiter='|'):
    nm[r['GEOID_COUNTY_20']]=r['NAMELSAD_COUNTY_20']; z=r['GEOID_ZCTA5_20']; a=float(r['AREALAND_PART'] or 0)
    if z and a>Z.get(z,(0,-1))[1]: Z[z]=(r['GEOID_COUNTY_20'],a)
D=defaultdict(float); V=defaultdict(float); mix=defaultdict(float)
for p,(e,m) in T.items():
    n=sum(pc[p].values())
    for c,k in pc[p].items():
        D[c]+=e*k/n; V[c]+=(m*k/n)**2
        if k/n<.95: mix[c]+=e*k/n
json.dump({'tel':D,'moe':{c:v**.5 for c,v in V.items()},'mix':mix,'name':nm,'zip':{z:v[0] for z,v in Z.items()}},open('den.json','w'))
print(len(T),sum(D.values()),len([p for p in T if p not in pc]))
for c,e in sorted(D.items(),key=lambda x:-x[1])[:60]: print(c,nm.get(c),round(e),'±',round(V[c]**.5),'shared',round(100*mix[c]/e))
