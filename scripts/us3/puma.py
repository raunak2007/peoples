import json,csv,glob,re
from collections import defaultdict
pm={}
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pm[r['STATEFP']+r['COUNTYFP']+r['TRACTCE']]=r['STATEFP']+r['PUMA5CE']
B=defaultdict(lambda:[0,0,0,0])
for l in open('pop.txt'):
    if l.startswith('795'):
        a=l.strip().split('|'); q=a[0].split('US')[1]; B[q]=[float(x or 0) for x in a[1:5]]
NM={}
for f in glob.glob('../ind/pu*.json'):
    d=json.load(open(f))
    def w(o):
        if isinstance(o,dict):
            if 'features' in o: [w(x) for x in o['features']]
            elif 'attributes' in o: a=o['attributes']; s=re.search(r'pu(\d*)',f)[1] or '06'; NM[(a.get('GEOID') or s+a['PUMA'])]=a.get('NAME') or a['BASENAME']
            else: NM.update({k:v for k,v in o.items() if isinstance(v,str)})
    w(d)
P=json.load(open('pu.json')); print(len(B),len(NM),list(NM.items())[:2])
for i,t in((0,'BD'),(1,'PK')):
    print('\n',t)
    for q,v in sorted(B.items(),key=lambda x:-x[1][i])[:34]:
        l=P['Pu'].get(q,{}); n=sum(l.values()) or 1
        print(q,NM.get(q),f'{v[i]:.0f}±{v[i+2]:.0f}',f"n={P['PN'].get(q,0)} urdu {100*l.get('1360',0)/n:.0f} pun {100*l.get('1420',0)/n:.0f} pash {100*l.get('1327',0)/n:.0f}" if i else '')
print('\nPashto/Punjabi top'); 
for c,t in(('1327','Pashto'),('1420','Punjabi')):
    print(t,[(NM.get(q),l.get(c,0),round(100*l.get(c,0)/sum(l.values())),P['PN'][q]) for q,l in sorted(P['Pu'].items(),key=lambda x:-x[1].get(c,0))[:9]])
