import csv,sys
A={r['county']:r for r in csv.DictReader(open('scripts/cantonese_pums_2020_2024.csv'))}
def tot(f,ov={}):
    N=T=0; ny=0; S=sum(int(r['speakers']) for r in A.values()); sys.path.insert(0,'scripts'); import make_regional_subgroups as m
    rows={r['place_name']:r for r in csv.DictReader(open(f)) if r['iso3']=='USA' and 'han' in r['from_group']}
    for n,r in A.items():
        p='*' if n=='*' else m.county_place(n); mix=dict(x.split(':') for x in rows[p]['to_mix'].split('|')); s=ov.get(p,float(mix.get('eas.han.foochow',0))); v=s*int(r['speakers'])/S*4.77e6; N+=v; ny+=v if p in('New York/Queens','New York/Kings','New York/New York','New York/Richmond') else 0
    return round(N),round(ny)
import sys; print(tot(sys.argv[1],{'Massachusetts/Norfolk':.140,'Massachusetts/Middlesex':.040,'New York/New York':.2,'Missouri/St. Louis':.086,'Hawaii/Honolulu':.074,'Texas/Fort Bend':.050,'New York/Queens':.402,'New York/Kings':.254}))
