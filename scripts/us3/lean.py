import json,csv,re,numpy as np
from collections import defaultdict
PKR=re.search(r"^PKR=(\{.*\})$",open('../pb/reg.py').read(),re.M)[1]; PKR=eval(PKR)
PKR['KP']='Abbottabad Bajaur Bannu Battagram Buner Charsadda Chitral DeraIsmailKhan Hangu Haripur Karak Khyber Kohat Kohistan Kurram LakkiMarwat LowerDir Malakand Mansehra Mardan Mohmand NorthWaziristan Nowshera Orakzai Peshawar Shangla SouthWaziristan Swabi Swat Tank UpperDir'
nz=lambda s:re.sub('[^a-z]','',s.lower())
g={x['properties']['shapeID']:x['properties']['shapeName'] for x in json.load(open('../pb/gb_PAKold.json'))['features']}
reg={}
for k,n in g.items():
    for r,v in PKR.items():
        if nz(n) in {nz(x) for x in v.split()}: reg[k]=r
mp=json.load(open('map.json')); pop={l.split('|')[0][9:]:float(l.split('|')[2] or 0) for l in open('pop.txt') if l.startswith('0500')}; pop['09003']=pop['09110'];pop['09001']=pop['09120']
S=defaultdict(dict)
for c,u,d,f,s in csv.reader(open('../pb/pk_gb.csv')):
    if u=='US' : S[f][d]=float(s)
C={v[0]:(s,v[2],v[3]) for s,v in mp.items() if pop.get(v[0],0)>=1400 and s in S}; ks=sorted(C,key=lambda k:-pop[k])
O=[d for d in g if d in reg and all(S[C[k][0]].get(d,0)>0 for k in ks)]; print(len(ks),len(O),'missing',[g[d] for d in reg if d not in O])
Y=np.log(np.array([[S[C[k][0]][d] for d in O] for k in ks])); W=np.array([pop[k] for k in ks])**.5; W/=W.sum()
Z=Y-Y.mean(1,keepdims=True); Z-=(W[:,None]*Z).sum(0)
R=list(PKR); rg=np.array([reg[d] for d in O]); names=np.array([g[d] for d in O])
rng=np.random.default_rng(0)
def half(r):
    i=np.flatnonzero(rg==r); 
    if len(i)<2: return None
    c=[]
    for _ in range(100):
        p=rng.permutation(i); c.append(np.corrcoef(Z[:,p[:len(i)//2]].mean(1),Z[:,p[len(i)//2:]].mean(1))[0,1])
    return round(np.mean(c),2)
print('split-half',{r:(int((rg==r).sum()),half(r)) for r in R})
A=np.exp(np.array([Z[:,rg==r].mean(1) for r in R]).T)
P=json.load(open('pu.json')); 
pc=defaultdict(lambda:defaultdict(int))
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[r['STATEFP']+r['PUMA5CE']][r['STATEFP']+r['COUNTYFP']]+=1
L=defaultdict(lambda:defaultdict(float)); N=defaultdict(float)
for q,l in P['Pu'].items():
    n=sum(pc[q].values())
    for c,k in pc[q].items():
        N[c]+=P['PN'][q]*k/n
        for a,b in l.items(): L[c][a]+=b*k/n
i=[j for j,k in enumerate(ks) if N[k]>=60]; f=lambda l:np.array([100*L[ks[j]][l]/sum(L[ks[j]].values()) for j in i]); pa,pu,ur=f('1327'),f('1420'),f('1360')
print(len(i))
from scipy.stats import spearmanr
for r in R: x=np.log(A[i][:,R.index(r)]); print(f'{r:<28} Pashto {np.corrcoef(x,pa)[0,1]:.2f}/{spearmanr(x,pa)[0]:.2f} Punjabi {np.corrcoef(x,pu)[0,1]:.2f}/{spearmanr(x,pu)[0]:.2f}')
print('county',R)
for j,k in enumerate(ks):
    if j<48 or A[j].max()>1.5: t=np.argsort(-Z[j]); print(f'{C[k][1][:18]:<18} {C[k][2][:10]:<10}',' '.join(f'{x:4.2f}' for x in A[j]),'|',', '.join(f'{names[x]} {np.exp(Z[j,x]):.1f}' for x in t[:6]))
