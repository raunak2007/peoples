import json,subprocess
from concurrent.futures import ThreadPoolExecutor as T
f=lambda u:json.loads(subprocess.run(['curl','-sSL','-m','40','--retry','2',u],capture_output=True).stdout)
v=f('https://api.census.gov/data/2000/dec/sf3/variables.json')['variables']; from collections import Counter
import re; c=Counter(x['group'] for k,x in v.items() if re.match(r'(P|PCT|H|HCT)\d+[A-Z]?\d{3}$',k)); print(len(c),sum(c.values()))
srt=lambda g:(['P','PCT','H','HCT'].index(re.match('[A-Z]+',g)[0]),int(re.search(r'\d+',g)[0]),re.sub(r'^[A-Z]+\d+','',g))
G=sorted([g for g in c if re.match(r'(P|PCT|H|HCT)\d',g)],key=srt); s=1;n=0;o={}
G=[g for g in G if not re.search('[A-Z]$',g)]+[]  # base first
for g in sorted([g for g in c if re.match(r'(P|PCT|H|HCT)\d',g)],key=lambda g:(srt(g)[0],srt(g)[2]!='',srt(g)[1],srt(g)[2])):
    if n+c[g]>250: print('seg',s,n+5); s+=1; n=0
    o[g]=(s,5+n); n+=c[g]
print({g:o[g] for g in('P001','P021','P024','PCT016','PCT017','PCT018') if g in o}); json.dump(o,open('seg.json','w'))
