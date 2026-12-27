import zipfile
from collections import Counter
C=Counter();N=Counter()
with zipfile.ZipFile('dl/p5.zip').open('PUMS5_06.TXT') as f:
    for l in f:
        if l[:1]==b'H': pu=l[13:18].decode(); sd=pu[:3]=='081'
        elif sd and l[27:29]==b'02':
            b=int(l[71:74]); y=l[77:81].strip(); y=int(y) if y else 0; a=int(l[24:26]); r='CA' if b==6 else 'OTH_US' if b<60 else 'MX' if b==303 else 'ABR'
            d='-' if r!='MX' else '<70' if y<1970 else f'{y//10%10}0s'; k=(pu,r,d,0 if a<25 else 1 if a<65 else 2,l[75:76]==b'4'); C[k]+=int(l[12:16]); N[k]+=1
def P(f,i): 
    W=sum(v for k,v in C.items() if f(k)); c=Counter()
    for k,v in C.items():
        if f(k): c[k[i]]+=v
    return W,sum(v for k,v in N.items() if f(k)),{a:round(100*x/W) for a,x in sorted(c.items(),key=str)}
print('2000 all',P(lambda k:1,1),'25+',P(lambda k:k[3]>0,1),'65+',P(lambda k:k[3]==2,1)); print('entry',P(lambda k:k[1]=='MX',2),'nat',P(lambda k:k[1]=='MX',4))
for u in sorted({k[0] for k in C}): print(u,P(lambda k:k[0]==u and k[3]>0,1),P(lambda k:k[0]==u and k[1]=='MX',2))
