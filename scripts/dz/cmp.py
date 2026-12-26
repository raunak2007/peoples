import json,csv,numpy as np
from collections import defaultdict
T=defaultdict(lambda:defaultdict(int))
for r in csv.DictReader(open('n/k_CD.csv')):
    if r['OBS_VALUE']: T[r['REF_AREA'][-4:]][r['CHARACTERISTIC']]=int(float(r['OBS_VALUE']))
m={"Montréal":'2466',"Laval":'2465',"Champlain":'2458',"Québec":'2423',"L'Assomption":'2460',"Moulins":'2464',"Outaouai":'2481',"Roussillon":'2467',"Sherbrook":'2443',"Blainville":'2473',"Maskoutains":'2454',"Ottawa":'3506',"Toronto":'3520',"Peel":'3521',"No. 6/CA1":'4806',"No. 11/CA1":'4811',"No. 11/CA3":'4611'}
O={l:json.load(open(f'c_DZ_{l}.json')) for l in('0.03','0.1','0.3')}; i=O['0.1']['R'].index('Kabylie'); X=[];Y=[];W=[]
for k,v in O['0.1']['k'].items():
    c=[d for n,d in m.items() if n in k]
    if not c: print('?',k); continue
    t=T[c[0]]; s=100*t['479']/t['1561']; e=[round(O[l]['k'][k][0][i]) for l in O]
    print(f"{k:<45} born {t['1561']:>6} Kabyle speakers/born {s:.0f}  model Kabylie {e} ±{v[1][i]:.0f} tie {v[2]:.0f}")
    X.append(s);Y.append(e[1]);W.append(t['1561'])
print(len(X),'r',np.corrcoef(X,Y)[0,1]); rk=lambda a:np.argsort(np.argsort(a)); print('rank r',np.corrcoef(rk(X),rk(Y))[0,1])
