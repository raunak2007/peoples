from q import *
from concurrent.futures import ThreadPoolExecutor
r=get('https://api.census.gov/data/2023/acs/acs5/pums',{'get':'PWGTP,LANP,POBP,PUMA','for':'public use microdata area:07301','in':'state:06','LANP':'2050'},25); print('PUMS',str(r)[:300])
r=get('https://api.census.gov/data/2023/acs/acs5',{'get':'NAME,B05006_001E','for':'zip code tabulation area:92130'},20); print('ACS',str(r)[:300])
z=['92130','92111']
r=get('https://api.censusreporter.org/1.0/data/show/latest',{'table_ids':'B05006','geo_ids':','.join('86000US'+a for a in z)},25); print('CR',str(r)[:300])
if 'tables' in r:
    c=r['tables']['B05006']['columns']; k=[a for a in c if any(w in c[a]['name'] for w in('China','Hong Kong','Taiwan'))]; print(r['release'],[(a,c[a]['name']) for a in k])
    for g,v in r['data'].items(): print(g,[(v['B05006']['estimate'][a],v['B05006']['error'][a]) for a in k])
