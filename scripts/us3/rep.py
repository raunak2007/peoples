import json,csv,numpy as np
from collections import defaultdict,Counter
O={}
for w in('bd','pk'):
    for l in('0.03','0.1','0.3'):
        d={}
        for p in range(3): R,o=json.load(open(f'o_{w}_{l}_{p}.json')); d.update(o)
        O[w,l]=(R,d)
for w in('pk','bd'):
    R,d=O[w,'0.1']; print('\n',w,[r[:14] for r in R])
    for k,v in sorted(d.items(),key=lambda x:-x[1][2]):
        i=R.index('Gujrat-Sialkot-Gujranwala' if w=='pk' else 'Sylhet'); j=R.index('AJK') if w=='pk' else R.index('Rest (north/west)')
        print(f"{v[0][:20]:<20} {v[1][:12]:<12} {v[2]:>6.0f}±{v[3]:<5.0f}{v[4]:>5.0f}",' '.join(f'{x:>3.0f}' for x in v[5]),'±',' '.join(f'{x:>2.0f}' for x in v[6]),'| lam',[round(O[w,l][1][k][5][i]) for l in('0.03','0.3')],[round(O[w,l][1][k][5][j]) for l in('0.03','0.3')])
    A=np.array([v[5] for v in d.values()]); W=np.array([v[2] for v in d.values()]); print('weighted mean',(A*W[:,None]).sum(0)/W.sum())
    for l in('0.03','0.3'):
        B=np.array([O[w,l][1][k][5] for k in d]); print('lam',l,'corr by region',[round(np.corrcoef(A[:,i],B[:,i])[0,1],2) for i in range(len(R))],'mean abs diff',abs(A-B).mean(0).round(1))
pc=defaultdict(Counter)
for r in csv.DictReader(open('../reddy/tp.txt',encoding='utf-8-sig')): pc[r['STATEFP']+r['PUMA5CE']][r['STATEFP']+r['COUNTYFP']]+=1
FP=dict(ca='06',tx='48',ny='36',va='51',nj='34',il='17',md='24',mi='26',ga='13',pa='42',fl='12')
L=defaultdict(Counter);Nn=defaultdict(Counter);Pu=defaultdict(Counter);PN=Counter(); LB=defaultdict(Counter)
for s,f in FP.items():
    for pu,pob,lan,wt,age,yo in json.load(open(f'm_{s}.json')):
        q=f+pu.zfill(5); n=sum(pc[q].values()); pob=pob.lstrip('0'); lan=lan.lstrip('0') or 'E'
        if pob=='231': Pu[q][lan]+=int(wt); PN[q]+=1
        for c,k in pc[q].items(): (L if pob=='231' else LB)[c][lan]+=int(wt)*k/n; Nn[c][pob]+=k/n
json.dump({'Pu':Pu,'PN':PN},open('pu.json','w'))
R,d=O['pk','0.1']; X=[]
allp=Counter()
for q in Pu: allp.update(Pu[q])
print('langs PK born',allp.most_common(12))
print('\ncounty n born; urdu punjabi pashto english sindhi?')
for k,v in sorted(d.items(),key=lambda x:-x[1][2]):
    if Nn[k]['231']<60: continue
    t=sum(L[k].values()); sh={a:100*L[k][a]/t for a in('1360','1420','1327','E')}; X.append((v[5],sh['1420'],sh['1327'],Nn[k]['231'])); print(v[0],v[1],round(Nn[k]['231']),round(t),{a:round(b) for a,b in sh.items()})
P=np.array([x[0] for x in X]); pj=np.array([x[1] for x in X]); ps=np.array([x[2] for x in X]); print(len(X))
for i,r in enumerate(R): print(r,'corr Punjabi %.2f Pashto %.2f'%(np.corrcoef(P[:,i],pj)[0,1],np.corrcoef(P[:,i],ps)[0,1]))
pj_=P[:,[R.index(x) for x in('Lahore','South Punjab','Faisalabad-Sargodha','Gujrat-Sialkot-Gujranwala')]].sum(1); print('all Punjab vs punjabi',np.corrcoef(pj_,pj)[0,1])
