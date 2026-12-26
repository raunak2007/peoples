import sys; sys.path.insert(0,'.')
import numpy as np, pandas as pd
from pipeline import overlay as o
from pipeline.taxonomy import validate_all
H='eas.han.unspecified'
rows=[r for r in o._rows('convert.csv') if r['iso3']=='USA' and r['from_group'].strip()==H]
lab={r['place_name']:i for i,r in enumerate(rows)}
o._place_labels=lambda iso,r,c,l,cells,reg:(c,l,{lab[r['place_name']]} if r['place_name'] in lab else set(),False)
tpl=dict(label=0,group_id=H,count=1000.0)
c=pd.DataFrame([{**tpl,'label':i} for i in lab.values()])
c['unit_id']='u';c['basis']='x';c['confidence']='x';c['source_id']='x';c['year']=None
out,_=o.convert('USA',c,np.zeros(1),None,{})
p=out.groupby(['label','group_id'])['count'].sum().unstack(fill_value=0)
bad=0;n=0
for r in rows:
    m={a.split(':')[0]:float(a.split(':')[1]) for a in r['to_mix'].split('|')}; sh=float(r['share_of_from']); t=sum(m.values()); g=p.loc[lab[r['place_name']]]
    ok=abs(g.sum()-1000)<1e-6 and all(abs(g[k]-1000*sh*v/t)<1e-6 for k,v in m.items()) and abs(g[H]-1000*(1-sh))<1e-6
    bad+=not ok; n+='eas.han.foochow' in m
    if r['place_name'] in('Illinois/Cook','Massachusetts/Suffolk'): print(r['place_name'],g[g>0].round(1).to_dict())
print('rows',len(rows),'with foochow',n,'bad',bad)
e=validate_all(); print('validate_all errors',len(e)); print([x for x in e if 'regional_subgroups' in x or 'foochow' in x][:5])
