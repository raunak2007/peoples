import zipfile
f=zipfile.ZipFile('dl/a80.zip').open('STF3AXCA.TXT'); T=lambda r,b,n:[int(r[b-1+9*i:b+8+9*i]) for i in range(n)]
from collections import Counter
X=Counter();o=[]
while True:
    r=f.read(12096)
    if len(r)<12096: break
    r=r.decode('latin1')
    if r[39:42]=='073': 
        X[r[9:11]]+=1
        if r[49:53]=='0058' or (r[9:11]=='11'): a,g,n=T(r,2788,19),T(r,2959,6),T(r,3166,4); o.append((r[9:11],r[49:55],sum(n),'ital single/multi',a[7],g[4],'born CA/other/abroad/foreign',n))
print(X); [print(x) for x in o]
