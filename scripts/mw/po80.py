import zipfile
from collections import Counter
f=zipfile.ZipFile('dl/a80.zip').open('STF3AXCA.TXT'); T=lambda r,b,n:[int(r[b-1+9*i:b+8+9*i]) for i in range(n)]
X=Counter();D={}
while True:
    r=f.read(12097)
    if len(r)<12096: break
    if r[39:42]!=b'073': continue
    r=r.decode('latin1'); X[r[9:11]]+=1
    if r[9:11]=='32' and r[49:53].strip(): a,g,n=T(r,2788,19),T(r,2959,6),T(r,3166,4); D[r[49:55]]=(sum(n),a[10],a[7]+g[4],n)
    if r[9:11]=='11': a,g,n=T(r,2788,19),T(r,2959,6),T(r,3166,4); print('1980 county',sum(n),'port',a[10],'ital',a[7]+g[4])
print(X,len(D)); print('tract58',{k:v for k,v in D.items() if k.startswith('0058')}); print('top portuguese 1980',sorted(((v[1],k,v[0]) for k,v in D.items()),reverse=True)[:10]); print('top ital share',sorted(((round(100*v[2]/v[0],1),k,v[0]) for k,v in D.items() if v[0]>500),reverse=True)[:5])
s=open('dl/b80.txt','rb').read().decode('latin1')
for i in range(0,len(s),12096):
    r=s[i:i+12096]
    if r[9:11]=='35' and r[82:87] in('92106','92107','92110','92113','92101'): a,n=T(r,2788,19),T(r,3166,4); print('1980 zip',r[82:87],sum(n),'port',a[10])
