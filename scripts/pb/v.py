import re,json,numpy as np
U=json.load(open('../ca2/ukl.json')); d=json.load(open('../ca2/eth.json'))['observations']; E={}
for x in d:
    a,b=x['dimensions'][0]['option'],x['dimensions'][1]['option']
    if 'Pakistani' in b or 'Bangladeshi' in b: E.setdefault(a,{})['P' if 'Pakistani' in b else 'B']=x['observation']
print('Pakistani',sorted(((v.get('P',0),k) for k,v in E.items()))[::-1][:14]); print('Bangladeshi',sorted(((v.get('B',0),k) for k,v in E.items()))[::-1][:14])
for l in('.03','.1','.3'):
    A=[];P=[];L=[]
    t=open(f'y_uk{l}.txt').read(); R=eval(re.search(r'PK UK (\[.*?\])',t)[1]); 
    for n,v in re.findall(r'^(.{26}) *\d+ \[([\d ]+)\]',t,re.M):
        n=n.strip(); v=[int(x) for x in v.split()]
        if n in U and E.get(n,{}).get('P',0)>5000: u=U[n]; A.append(v[R.index('AJK')]); K=v[R.index('KP/Hazara')]; P.append(100*u['Pahari']/(u['Pahari']+u['Urdu'])); L.append((K,100*u['Pashto']/E[n]['P']))
    print(l,len(A),'AJK vs Pahari share corr %.2f'%np.corrcoef(A,P)[0,1],'KP vs Pashto %.2f'%np.corrcoef(*zip(*L))[0,1],'mean AJK',np.mean(A).round())
