import json,re,csv,glob
from collections import defaultdict,Counter
NM={}
def w(o,s):
    if isinstance(o,dict):
        for x in o.get('features',[]): a=x['attributes']; NM[a.get('GEOID') or s+a['PUMA']]=a.get('NAME') or a.get('BASENAME')
for f in glob.glob('../ind/pu*.json')+glob.glob('../w/map*.json'):
    s=re.search(r'(\d\d)\.json',f); w(json.load(open(f)),s[1] if s else '06')
S={};
for x in csv.DictReader(open('b18.dat'),delimiter='|'):
    if x['GEO_ID'].startswith('795P200US'): S[x['GEO_ID'][9:]]=(int(x['B02018_E002'])+int(x['B02018_E008']),int(x['B02018_E021']))
b=dict(l.strip().split('|') for l in open('b01.dat'))
json.dump({k:[NM.get(k),*S[k],int(b['795P200US'+k])] for k in S},open('pu.json','w'))
print(len(NM),len(S),Counter(k[:2] for k in S if k not in NM and S[k][0]>3000))
for k in sorted(S):
    if S[k][0]>3500 and k[:2] in('06','34','48','53','25','17','36','42','24','51','04'): print(k,S[k][0],round(100*S[k][1]/int(b['795P200US'+k]),1),(NM.get(k) or '?')[:85])
