import csv,re
from collections import defaultdict
N={'596':'Bengali','609':'Sindhi','611':'Urdu','617':'Pashto','607':'Punj','1714':'E_Pak','1767':'E_Bang','1893':'E_Pashtun','1639':'B_Pakrec','1627':'B_Bangrec'}
gn=dict(re.findall(r'<[a-z]*:?Code [^>]*?id="(2021A0005\d+)"[^>]*>.*?<[a-z]*:?Name xml:lang="en">([^<]*)<',open('g.xml',encoding='utf8').read(),re.S))
for g in('CSD','FSA'):
    T=defaultdict(lambda:defaultdict(float))
    for r in csv.DictReader(open(f'p_{g}.csv')):
        if r['CHARACTERISTIC'] in N and r['OBS_VALUE']: T[r['REF_AREA']][N[r['CHARACTERISTIC']]]=float(r['OBS_VALUE'])
    print(g,{n:int(sum(v[n] for v in T.values())) for n in N.values()})
    for e in('E_Pak','E_Bang'):
        print(e); 
        for k in sorted(T,key=lambda k:-T[k][e])[:20 if g=='CSD' else 16]: v=T[k]; print('  ',gn.get(k,k[-3:]),{n:int(v[n]) for n in (('E_Pak','Urdu','Pashto','Sindhi','E_Pashtun','Punj') if e=='E_Pak' else('E_Bang','Bengali'))})
r=list(csv.reader(open('ts/census2021-ts024-ltla.csv')));H={'Urdu':59,'Punj':61,'Pahari':62,'Bengali':63,'Pashto':r[0].index(next(h for h in r[0] if 'Pashto' in h))}
t={n:sum(float(x[i]) for x in r[1:]) for n,i in H.items()}; print('E&W',t)
U={x[1]:{n:int(float(x[i])) for n,i in H.items()} for x in r[1:]}
for n in('Pahari','Urdu','Bengali','Pashto'): print(n,[(k,U[k][n]) for k in sorted(U,key=lambda k:-U[k][n])[:12]])
import json; json.dump(U,open('ukl.json','w'))
