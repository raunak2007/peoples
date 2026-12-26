import zipfile,csv,io,json,sys
from collections import Counter,defaultdict
z=zipfile.ZipFile('../dl/dre.zip'); C=defaultdict(Counter)
for x in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]),encoding='latin-1')):
    if (x['county_name'] or '').upper().strip()!='SAN DIEGO' or 'corp' in x['lic_type'].lower(): continue
    C[x['zip_code'][:5]][x['lastname_primary'].upper().strip().split(' ')[0].split(',')[0]]+=1
json.dump(C,open('dz.json','w'))
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI','XU','ZHU','SHEN','GU','QIAN','YAO','ZHAO','SUN','GUO','GAO','CHAN','WONG','TSAI','HSU','CHANG','LEE']
for k in sorted(C,key=lambda k:-sum(C[k][s] for s in S[:18]))[:14]: print(k,sum(C[k][s] for s in S[:18]),[C[k][s] for s in S])
