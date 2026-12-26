import zipfile,io,json,re
z=zipfile.ZipFile('pca.zip'); n=[x for x in z.namelist() if x.endswith('.csv')][0]
f=io.TextIOWrapper(z.open(n),encoding='latin1'); h=next(f).rstrip('\n').replace('"','').split(',')
rc=[c for c in h if c.startswith('RAC2P')]; C=['PUMA','POBP','LANP','AGEP','YOEP',*rc,'NAICSP','OCCP','SERIALNO']+['PWGTP']+[f'PWGTP{i}' for i in range(1,81)]
I=[h.index(c) for c in C]; pl=h.index('LANP'); pb=h.index('POBP')
L={'1340','1350','1360','1380','1420','1435','1440','1450','1500','1540','1730','1737','1750','1765'}; o=[]
for l in f:
    r=l.rstrip('\n').split(',')
    if r[pl].strip('"').lstrip('0') in L or r[pb].strip('"').lstrip('0')=='210': o.append([r[i].strip('"') for i in I])
json.dump({'c':C,'r':o},open('ca.json','w')); print(rc,len(o))
