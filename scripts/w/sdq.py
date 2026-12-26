import pandas as pd,numpy as np,csv,json
d=pd.read_pickle('sd.pkl'); R=[f'PWGTP{i}' for i in range(1,81)]
nm={7315:'Kearny Mesa/Clairemont (Convoy)',7311:'NW/Del Mar Mesa',7326:'San Dieguito/Encinitas',7312:'Mira Mesa',7308:'R.Bernardo/Poway',7310:'Coast',7317:'Mid-City'}
def est(x,num,den):
    a=x[num(x)];b=x[den(x)]; e=a.PWGTP.sum()/max(b.PWGTP.sum(),1); r=a[R].sum().values/np.maximum(b[R].sum().values,1); return '%3.0f±%.0f'%(e*100,164.5*np.sqrt(4/80*((r-e)**2).sum()))
def row(n,x):
    nl=lambda x:x.LANP.isin([2000,2050,2030]); al=lambda x:x.LANP.isin([1970,2000,2050,2030]); b=lambda x:x.POBP.isin([207,209,240])
    print(f"{n:34s} speakers {x[al(x)].PWGTP.sum():6d} named n={nl(x).sum():4d} | Cant {est(x,lambda x:x.LANP==2050,nl)} Mand {est(x,lambda x:x.LANP==2000,nl)} MinNan {est(x,lambda x:x.LANP==2030,nl)} | born n={b(x).sum():4d} {x[b(x)].PWGTP.sum():6d} PRC {est(x,lambda x:x.POBP==207,b)} HK {est(x,lambda x:x.POBP==209,b)} TW {est(x,lambda x:x.POBP==240,b)}")
for p,n in nm.items(): row(n,d[d.PUMA==p])
row('County',d)
r=list(csv.DictReader(open('../dl2/b05006.txt'),delimiter='|'))
f=lambda x,i,c:int(x[f'B05006_{c}{i:03d}'] or 0)
r.sort(key=lambda x:-f(x,49,'E'))
print('ZCTA total PRC HK TW (moe)')
for x in r[:22]: print(x['GEO_ID'][-5:],[(f(x,i,'E'),f(x,i,'M')) for i in(49,50,51,52)])
for x in r:
    if x['GEO_ID'][-5:] in('92111','92123','92117') : print('*',x['GEO_ID'][-5:],[(f(x,i,'E'),f(x,i,'M')) for i in(49,50,51,52)])
src=open('six.py').read(); ns={}; exec(src[:src.index("D=json.load")],ns); C=json.load(open('dz.json')); SS=ns['S']
for n,z in {'92130 Carmel V':['92130'],'92127/8/9 PQ/RB':['92127','92128','92129'],'92126 Mira Mesa':['92126']}.items():
    y=np.array([sum(C[k].get(s,0) for k in z) for s in SS],float); q=np.percentile(ns['fit'](y),[5,50,95],0)*100
    print(n,int(y.sum()),dict(zip(ns['O'],['%.0f(%.0f-%.0f)'%(b,a,c) for a,b,c in q.T])))
