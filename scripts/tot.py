import sys,csv; sys.path.insert(0,'scripts'); import make_regional_subgroups as m
from pathlib import Path; from collections import Counter
SP=Path(sys.argv[1]); co=m.acs_tables(SP/'acs-county.xls'); st=m.acs_tables(SP/'acs-state.xls')
tot=sum(d.get('Chinese',0) for d in st.values()); L={m.county_place(n):d['Chinese'] for n,d in co.items() if d.get('Chinese',0)>=5000}
k=4.77e6/tot; T=Counter(); nyc=0
for r in csv.DictReader(m.OUT.open()):
    if r['iso3']=='USA' and r['from_group']=='eas.han.unspecified':
        pop=(L[r['place_name']] if r['place_name']!='*' else tot-sum(L.values()))*k; mix={a.split(':')[0]:float(a.split(':')[1]) for a in r['to_mix'].split('|')}
        sh=float(r['share_of_from']); assert 0<sh<=1
        f=pop*sh*mix.get('eas.han.foochow',0)/sum(mix.values()); T['foochow']+=f; T['cantonese']+=pop*sh*mix.get('eas.han.cantonese',0)/sum(mix.values())
        if r['place_name'] in('New York/Queens','New York/Kings','New York/New York','New York/Richmond'): nyc+=f
        if f>9000: print(r['place_name'],round(f,-3))
print({a:round(b,-3) for a,b in T.items()},'NYC foochow',round(nyc,-3))
