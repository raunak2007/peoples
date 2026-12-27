import zipfile
z=zipfile.ZipFile('dl/geo.zip'); G={}
for l in z.open(z.namelist()[0]):
    l=l.decode('latin1')
    if l[8:11]=='140' and l[11:13]=='00' and l[31:34]=='073': G[l[18:25]]=l[55:61]
print(len(G))
o={}
for l in zipfile.ZipFile('dl/s22.zip').open(zipfile.ZipFile('dl/s22.zip').namelist()[0]):
    r=l.decode().split(',')
    if r[4] in G: o[G[r[4]]]=[float(r[5+49]),float(r[114+15]),float(r[114])]
for l in zipfile.ZipFile('dl/s02.zip').open(zipfile.ZipFile('dl/s02.zip').namelist()[0]):
    r=l.decode().split(',')
    if r[4] in G: o[G[r[4]]]+=[float(x) for x in r[171:171+13]]
print('tract058 ital,bornItaly,fb | P021',o['005800']); print('county ital',sum(v[0] for v in o.values()),'born Italy',sum(v[1] for v in o.values()))
R=sorted(((v[0]/v[3],k,v[0],v[3]) for k,v in o.items() if v[3]>500),reverse=True); print(R[:6]); print(sorted(((v[1],k) for k,v in o.items()),reverse=True)[:6])
