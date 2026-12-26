import pandas as pd,numpy as np,csv,glob,sys
from collections import Counter,defaultdict
sys.path.insert(0,'~/oss/peoples/scripts'); import make_regional_subgroups as m
from pathlib import Path
R=[f'PWGTP{i}' for i in range(1,81)]
d=pd.concat([pd.read_pickle(f) for f in glob.glob('st/*.pkl')]); d['P']=d.STATE.astype(int)*100000+d.PUMA.astype(int)
C=defaultdict(Counter)
for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')): C[int(r['STATEFP']+r['PUMA5CE'])][r['STATEFP']+r['COUNTYFP']]+=1
top={p:c.most_common(1)[0] for p,c in C.items()}; d['cty']=d.P.map(lambda p:top[p][0]); pure={p:top[p][1]/sum(C[p].values()) for p in C}
miss=d.P.map(lambda p:p in C); assert miss.all()
def sh(x):
    a=x[x.LANP==2050];b=x[x.LANP.isin([2000,2050])]; B=b.PWGTP.sum(); e=a.PWGTP.sum()/B; r=a[R].sum().values/np.maximum(b[R].sum().values,1)
    return e,1.645*np.sqrt(4/80*((r-e)**2).sum()),len(b),x[x.LANP.isin([1970,2000,2050])].PWGTP.sum(),B
co=m.acs_tables(Path('../acs-county.xls')); L={n:v for n,v in co.items() if v.get('Chinese',0)>=5000}
import urllib.request,subprocess
fips={}
for l in subprocess.run(['curl','-s','-m','30','https://www2.census.gov/geo/docs/reference/codes2020/national_county2020.txt'],capture_output=True,text=True).stdout.splitlines()[1:]:
    a=l.split('|'); fips[f'{a[4]}, {a[0]}']=a[1]+a[2]
out=[]; used=set()
for n,v in L.items():
    k=fips.get(n)
    if k is None: print('no fips',n); continue
    x=d[d.cty==k]; used.add(k)
    den=sum(v.get(q,0) for q in('Cantonese','Mandarin','Wu','Hakka','Fuchow','Kan-Hsiang','Kan, Hsiang')); old=v.get('Cantonese',0)/den
    if not len(x): print('no puma',n); continue
    e,moe,nn,sp,B=sh(x); out.append((n,v['Chinese'],old,e,moe,nn,sp,min(pure[p] for p in x.P.unique())))
o=pd.DataFrame(out,columns='county old_spk old new moe n new_spk purity'.split()).sort_values('old_spk',ascending=False); o.to_csv('canto_old_new.csv',index=False)
print(o.round(2).to_string(index=False))
print('US new',[round(z,3) for z in sh(d)[:2]],sh(d)[2:]); print('rest new',[round(z,3) for z in sh(d[~d.cty.isin(used)])])
print('counties',len(o),'down',(o.new<o.old).sum(),'sig down',(o.new+o.moe<o.old).sum(),'sig up',(o.new-o.moe>o.old).sum())
print('weighted by new speakers: old',round((o.old*o.new_spk).sum()/o.new_spk.sum(),3),'new',round((o.new*o.new_spk).sum()/o.new_spk.sum(),3))
