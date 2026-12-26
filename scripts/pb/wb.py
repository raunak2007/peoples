import csv,json,zipfile,numpy as np
from collections import defaultdict,Counter
z=zipfile.ZipFile('ind2.zip'); N={f['properties']['GID_2']:f['properties']['NAME_2'] for f in json.loads(z.read(z.namelist()[0]))['features'] if 'Bengal' in f['properties']['NAME_1']}
S=defaultdict(lambda:defaultdict(list)); C=defaultdict(lambda:defaultdict(dict))
for a,b,u,f,s in csv.reader(open('wb.csv')):
    if u in N: S[b][N[u]].append(float(s)); C[b][f][N[u]]=float(s)
G='SA QA AE KW OM BH'.split(); W='US GB CA AU'.split(); V=[c for c in G+W+['MY','SG','MV','IT','IN'] if c in S]
print('countries',{c:len(C[c]) for c in S})
med={c:{d:np.median(v) for d,v in S[c].items()} for c in V}; avg={c:np.mean(list(med[c].values())) for c in V}
g=lambda d,cs:np.exp(np.mean([np.log(max(med[c].get(d,.5),.5)/avg[c]) for c in cs if c in med]))
print('rel to WB avg=1'); print(f"{'':18}"+' '.join(f'{c:>5}' for c in V)+'   Gulf  West  G/W')
for d in sorted(N.values(),key=lambda d:-g(d,G)): print(f'{d:18}'+' '.join(f'{med[c].get(d,0)/avg[c]:5.2f}' for c in V)+f'  {g(d,G):5.2f} {g(d,W):5.2f} {g(d,G)/g(d,W):5.2f}')
