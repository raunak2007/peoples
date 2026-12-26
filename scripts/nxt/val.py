import json,csv,numpy as np
from collections import defaultdict,Counter
from scipy.stats import spearmanr
FP=dict(ca='06',tx='48',ny='36',va='51',nj='34',il='17',md='24',ga='13',pa='42',fl='12',wa='53',ma='25',mn='27',oh='39',nc='37')
pc=defaultdict(Counter)
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[r['STATEFP']+r['PUMA5CE']][r['STATEFP']+r['COUNTYFP']]+=1
L=defaultdict(lambda:defaultdict(Counter)); N=defaultdict(Counter); PU=defaultdict(lambda:defaultdict(Counter)); Y=defaultdict(lambda:defaultdict(Counter)); PN=defaultdict(Counter)
for s,f in FP.items():
    for pu,pob,lan,wt,age,yo in json.load(open(f'm_{s}.json')):
        q=f+pu.zfill(5); n=sum(pc[q].values()); lan=lan.lstrip('0') or 'E'; w=int(wt); PU[pob][q][lan]+=w; PN[pob][q]+=1
        for c,k in pc[q].items():
            L[pob][c][lan]+=w*k/n; N[pob][c]+=k/n
            if yo: Y[pob][c]['75-84' if int(yo)<1985 else '85-99' if int(yo)<2000 else '00+']+=w*k/n
sh=lambda p,c,ls:100*sum(L[p][c][x] for x in ls)/max(1,sum(L[p][c].values()))
T=dict(VN=('247',{'Chinese':['1970','2000','2030','2050']}),NG=('440',{'Yoruba':['6290'],'Igbo':['6370'],'Edoid':['6300']}),ET=('416',{'Amharic':['4590'],'Oromo':['4830'],'Tigrinya':['4640'],'Somali':['4840']}),GH=('421',{'Akan':['6120'],'Ga':['6205']}))
for C,(p,ls) in T.items():
    o=json.load(open(f'o_{C}.json')); R=o['R']; a=Counter()
    for c in PU[p].values(): a.update(c)
    t=sum(a.values()); print('\n##',C,t,[(x,round(100*v/t,1)) for x,v in a.most_common(12)])
    ks=[k for k in o['k'] if N[p][k]>=50]; X=np.array([o['k'][k][2] for k in ks]); Z=np.log(np.array([o['k'][k][3] for k in ks],float)); print(len(ks))
    V={n:np.array([sh(p,k,l) for k in ks]) for n,l in ls.items()}
    if C=='VN': V['since2000']=np.array([100*Y[p][k]['00+']/sum(Y[p][k].values()) for k in ks]); V['pre85']=np.array([100*Y[p][k]['75-84']/sum(Y[p][k].values()) for k in ks])
    for n,v in V.items(): print(n,{r:(round(np.corrcoef(X[:,i],v)[0,1],2),round(np.corrcoef(Z[:,i],v)[0,1],2)) for i,r in enumerate(R)})
    for i,k in enumerate(ks[:32]): print(o['k'][k][0],round(N[p][k]),{n:round(v[i]) for n,v in V.items()})
a=Counter()
for c in PU['313'].values(): a.update(c)
print('GT langs',a.most_common(10)); t=Counter({k:0 for k in a})
gl=[x for x in a if x not in('1200','E')]
for x in gl[:0]: pass
o=json.load(open('o_GT.json')); R=o['R']; ks=[k for k in o['k'] if N['313'][k]>=50]
import re; lab=json.load(open('lanp.json'))['values']['item']; may=[x for x in a if x in('3570','3500','3420') or re.search('Maya|Mam|quich|Kanj|Central Am|Indig|Other.*Am',next((v for k,v in lab.items() if k.lstrip('0')==x),''),re.I)]
print([(x,lab.get(x) or lab.get(x.zfill(4)),a[x]) for x in may]); v=np.array([sh('313',k,may) for k in ks]); X=np.array([o['k'][k][2] for k in ks]); print({r:(round(np.corrcoef(X[:,i],v)[0,1],2),round(np.corrcoef(np.log([o['k'][k][3][i] for k in ks]),v)[0,1],2)) for i,r in enumerate(R)}); print([(o['k'][k][0],round(x)) for k,x in sorted(zip(ks,v),key=lambda z:-z[1])[:14]])
def nm():
    import glob
    NM={}
    for f in glob.glob('../ind/pu*.json'):
        d=json.load(open(f)); s=re.search(r'pu(\d*)',f)[1] or '06'
        for x in d['features']: NM[s+x['attributes']['PUMA']]=x['attributes']['BASENAME']
    return NM
NM=nm()
for p,n,ls in(('440','Yoruba',['6290']),('440','Igbo',['6370']),('416','Oromo',['4830']),('416','Tigrinya',['4640']),('247','Chinese',['1970','2000','2030','2050']),('313','Mayan',may)):
    r=[(100*sum(c[x] for x in ls)/sum(c.values()),q) for q,c in PU[p].items() if PN[p][q]>=50]; print(n,[(NM.get(q,q)[:70],round(x),PN[p][q]) for x,q in sorted(r,reverse=True)[:9]])
