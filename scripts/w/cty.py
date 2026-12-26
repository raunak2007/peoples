import math; import sys; sys.argv=['x','none']; exec(open('fives.py').read().split("\nif k in(")[0])
x=co('29510'); c,m,q=cant(x); print('city',sp(x).PWGTP.sum(),q,'%.3f %.3f'%(c,m))
import ps
KX,cv,P=ps.load('29'); import csv
n=0;t=[]
for r in csv.DictReader(open('../dl2/t4129.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]
    if g[:5]=='29510':
        w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0); n+=w
print('city immigrants',n)
# best single circle in the city, clear of the county circles
G={l.split('\t')[1]:l.split('\t') for l in open('../dl2/g29.txt')}; W={}
for r in csv.DictReader(open('../dl2/t4129.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
    if w>0 and g in G: W[g]=(float(G[g][-1])*KX,float(G[g][-2])*110.57,w)
F=[(-90.425,38.737,7.41),(-90.574,38.515,10.57),(-90.378,38.545,6.68)]; best=(-9e9,)
for lon in np.arange(-90.31,-90.17,.004):
  for lat in np.arange(38.54,38.76,.004):
    for r in np.arange(2,9,.25):
        if any(r+f[2]+.1>math.hypot((lon-f[0])*KX,(lat-f[1])*110.57)*.996 for f in F): continue
        a=sum(w for g,(X,Y,w) in W.items() if g[:5]=='29510' and math.hypot(X-lon*KX,Y-lat*110.57)<=r); b=sum(w for g,(X,Y,w) in W.items() if g[:5]=='29189' and math.hypot(X-lon*KX,Y-lat*110.57)<=r); s=a-2*b
        if s>best[0]: best=(s,a,b,round(float(lon),3),round(float(lat),3),float(r))
print(best)
