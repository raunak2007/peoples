import sys,json; sys.argv=['x']
from reg import *
g=[(a,b,c,s) for a,b,c,s in gz('g41_USA.zip',True)]; t=STRtree([x[3] for x in g]); M_={}
for f in json.load(open('gb_USA.json'))['features']:
    p=shape(f['geometry']).buffer(0).representative_point()
    for i in t.query(p):
        if g[i][3].contains(p): M_[f['properties']['shapeID']]=(g[i][0],g[i][1],g[i][2],f['properties']['shapeName'])
nm=json.load(open('../reddy/den.json'))['name']
ST=dict(zip('Alabama Alaska Arizona Arkansas California Colorado Connecticut Delaware DistrictofColumbia Florida Georgia Hawaii Idaho Illinois Indiana Iowa Kansas Kentucky Louisiana Maine Maryland Massachusetts Michigan Minnesota Mississippi Missouri Montana Nebraska Nevada NewHampshire NewJersey NewMexico NewYork NorthCarolina NorthDakota Ohio Oklahoma Oregon Pennsylvania RhodeIsland SouthCarolina SouthDakota Tennessee Texas Utah Vermont Virginia Washington WestVirginia Wisconsin Wyoming'.split(),'01 02 04 05 06 08 09 10 11 12 13 15 16 17 18 19 20 21 22 23 24 25 26 27 28 29 30 31 32 33 34 35 36 37 38 39 40 41 42 44 45 46 47 48 49 50 51 53 54 55 56'.split()))
cl=lambda s:nz(re.sub(r'( County| Parish| city| Borough| Municipality| Census Area)$','',s))
F={(k[:2],nz(v)):k for k,v in nm.items()}; F2={(k[:2],cl(v)):k for k,v in nm.items() if not v.endswith(' city')}
pop={l.split('|')[0][9:]:l.strip().split('|')[1:3] for l in open('../us3/pop.txt') if l.startswith('0500')}
o={}; miss=[]
for sid,(gid,n,st,sn) in M_.items():
    s=ST.get(st); k=F.get((s,nz(sn))) or F2.get((s,cl(sn))) or F.get((s,nz(sn)+'city')) or F2.get((s,nz(n)))
    if k: o[sid]=(k,gid,nm[k],st)
    else: miss.append((n,st,sn))
print(len(M_),len(o),miss[:20]); got={v[0] for v in o.values()}
for c in(0,1):
    b=sorted(((float(v[c] or 0),k) for k,v in pop.items()),reverse=True)[:110]; print('unmatched',[(k,nm.get(k),x) for x,k in b if k not in got])
json.dump(o,open('../us3/map.json','w'))
