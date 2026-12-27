import zipfile
from collections import Counter
C={'037':'LA','059':'Orange','065':'Riverside','071':'San Bernardino','111':'Ventura','025':'Imperial','073':'San Diego'}
cnt={}
for l in open('dl/pq.txt',encoding='latin1'):
    a=l.split()
    if len(a)>5 and a[0]=='781' and a[4][:3] in C: cnt.setdefault(a[3],set()).add(C[a[4][:3]])
print({k:v for k,v in cnt.items() if len(v)>1}); K=Counter();T=Counter()
with zipfile.ZipFile('dl/p5.zip').open('PUMS5_06.TXT') as f:
    for l in f:
        if l[:1]==b'H': pu=l[13:18].decode(); c=cnt.get(pu); c=next(iter(c)) if c else None
        elif c:
            w=int(l[12:16]); T[c]+=w
            if l[27:29]==b'02':
                b=int(l[71:74]); y=l[77:81].strip(); r='CA' if b==6 else 'US' if b<60 else 'MX' if b==303 else 'AB'
                d='-' if r!='MX' else '<70' if int(y)<1970 else f'{int(y)//10%10}0s'; K[(c,r,d,int(l[24:26])>=25,l[75:76]==b'4')]+=w
def P(f,i):
    c=Counter()
    for k,v in K.items():
        if f(k): c[k[i]]+=v
    W=sum(c.values()); return {a:round(100*x/W) for a,x in sorted(c.items(),key=str)}
for c in list(C.values())+['ex']:
    g=(lambda k:k[0]==c) if c!='ex' else (lambda k:k[0]!='San Diego'); M=sum(v for k,v in K.items() if g(k)); print('2000',c,M,round(100*M/(T[c] or 1)),'all',P(g,1),'25+',P(lambda k:g(k) and k[3],1),'entry',P(lambda k:g(k) and k[1]=='MX',2),'nat',P(lambda k:g(k) and k[1]=='MX',4).get(True))
from dbf import rd
c9=Counter();p9=Counter()
for x in rd('dl/b301.dbf',lambda x:x['STATEFP']=='06' and x['CNTY'] in C,['STATEFP','CNTY','P0110002','P0010001']): c9[C[x['CNTY']]]+=int(x['P0110002']); p9[C[x['CNTY']]]+=int(x['P0010001'])
print('1990',{c:(c9[c],p9[c],round(100*c9[c]/p9[c],1)) for c in p9})
s=open('dl/b80.txt','rb').read().decode('latin1'); c8=Counter();p8=Counter()
for i in range(0,len(s),12096):
    r=s[i:i+12096]
    if r[9:11]=='36' and r[39:42] in C: v=[int(r[576+9*j:585+9*j]) for j in range(6)]; c8[C[r[39:42]]]+=v[1]; p8[C[r[39:42]]]+=sum(v)
print('1980',{c:(c8[c],p8[c],round(100*c8[c]/p8[c],1)) for c in p8})
