import json,re,csv
from collections import Counter,defaultdict
from cs import CL,K,pb
O=list(CL); sh=lambda c:' '.join(f'{100*c[o]/max(1,sum(c[x] for x in O)):5.1f}' for o in O)
print('cols',O)
# Punjab calibration
C=json.load(open('../pun/sc.json'))
for k in C:
    c=Counter(); u=0; t=0
    for n,v in C[k].items():
        t+=v
        if n in K: c[K[n]]+=v
        elif n in('SINGH','KAUR'): u+=v
    print('Punjab seats',k,t,'singh/kaur',u,dict(c),'per 100 candidates',{o:round(100*c[o]/t,1) for o in O})
def cov(names): pass
S={tuple(x) for f in('audt','de') for x in json.load(open(f'd_{f}.json'))}
P=defaultdict(dict)
for l,f,c,p,z,s in S:
    if not(s or pb(f)): continue
    a=[]
    if p=='ON' and c in('BRAMPTON','MISSISSAUGA','CALEDON'): a.append('Brampton/Mississauga/Caledon')
    if p=='ON' and z[:3] in('M9W','M9V'): a.append('Rexdale')
    if p=='BC' and c in('SURREY','DELTA'): a.append('Surrey/Delta')
    if p=='BC' and c in('ABBOTSFORD','MISSION'): a.append('Abbotsford')
    if p=='BC' and c in('VANCOUVER','BURNABY','RICHMOND','NEW WESTMINSTER'): a.append('Vancouver/Burnaby/Richmond')
    if p=='AB' and c=='CALGARY': a.append('Calgary')
    if p=='AB' and c in('EDMONTON','SHERWOOD PARK'): a.append('Edmonton')
    if p=='MB' and c=='WINNIPEG': a.append('Winnipeg')
    if p=='QC' and z[:2] in('H8','H9','H3','H4','H1','H7'): a.append('Montreal')
    for k in a+['CANADA all']: P[k][(l,f)]=1
def show(P):
    for k,d in sorted(P.items(),key=lambda t:-len(t[1])):
        c=Counter(K[l] for l,f in d if l in K); u=sum(1 for l,f in d if l in('SINGH','KAUR')); 
        if sum(c.values())<50: continue
        top={o:Counter(l for l,f in d if K.get(l)==o).most_common(5) for o in('Ramgarhia','Chamar-linked','Valmiki-linked')}
        print(f'{k:<30} all {len(d):>6} singh/kaur {u:>5} classed {sum(c.values()):>5} | {sh(c)} | ',c['Chamar-linked'],c['Valmiki-linked'],top if len(d)>900 else '')
show(P)
N=[y for f in('CA','NY','WA') for y in json.load(open(f'n_{f}.json'))]; print(len(N))
Q=defaultdict(dict)
A={'Fresno area':r'^(936|937|932[0-9][0-9])','Bakersfield':r'^(933)','Stockton/Modesto/Tracy':r'^95[23]','Sacramento/Yuba':r'^95[6789]','Bay Area':r'^(94[05]|95[01]|94[1-9])','Queens':r'^11[0134]','Long Island':r'^11[5678]','Los Angeles/OC/IE':r'^9[0-2]'}
for i,l,f,m,c,s,z in N:
    if not(pb(f) or 'SINGH' in m or 'KAUR' in m or m in('S','K') and pb(f)): continue
    Q['USA '+s][(l,f,i)]=1; Q['USA 5 states'][(l,f,i)]=1
    for k,v in A.items():
        if re.match(v,z): Q[k][(l,f,i)]=1
    if s=='WA' and c in('KENT','RENTON','AUBURN','SEATTLE','FEDERAL WAY','BELLEVUE'): Q['Seattle/Kent'][(l,f,i)]=1
for k in Q: Q[k]={(l,f+i):1 for l,f,i in Q[k]}
show(Q)
