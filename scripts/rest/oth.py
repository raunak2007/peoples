import re
s=open('ind.py').read().split("print('raw overlaps")[0]; exec(s)
G=[]
D={}
p=0
for l in open('dict.txt'):
    if l.startswith('OCCP'): p=1
    elif p and re.match(r'[A-Z0-9]+\s+(Character|Numeric)',l): p=0
    m=re.match(r'\s+(\d{4})\s+\.([A-Z]{3})-(.*)',l) if p else None
    if m: D[int(m[1])]=(m[2],m[3].strip())
w=WM[:,0]; x=C==7; g=pd.Series(w[x]).groupby([D.get(int(q),('?',))[0] for q in o[x]]).sum().sort_values(ascending=False)
print((100*g/w.sum()).round(1).to_dict())
t=pd.Series(w[x]).groupby([D.get(int(q),('?','?'))[1] for q in o[x]]).sum().sort_values(ascending=False); print((100*t/w.sum()).round(1).head(15).to_dict())
print('codes',len(D))
def one(n,m):
    r,k,b=st(m); print(n,[(NM[c],round(r[c][0],1),round(r[c][1],1)) for c in (0,1,2,3)],k,round(b))
pj=la==1420; s=d.STATE.to_numpy(); kk=d.k
for n,m in {'CA':s==6,'NY':s==36,'IN':s==18,'NJ':s==34,'WA':s==53,'TX':s==48,'Central Valley':((s==6)&kk.str[2:5].isin(['019','029','077','067','099','101','107','047']).to_numpy())}.items(): one('Punjabi '+n,pj&m); one('all Indian '+n,m)
one('Queens Punjabi',pj&kk.str.startswith('36044').to_numpy())
print('share of Indian truckers who speak Punjabi',WM[(C==0)&pj,0].sum()/WM[C==0,0].sum(),'in CA',WM[(C==0)&(s==6),0].sum()/WM[C==0,0].sum()); gj=la==1450
g3=(C==3)|(C==4); print('gas+conv: Gujarati',WM[g3&gj,0].sum()/WM[g3,0].sum(),'Punjabi',WM[g3&pj,0].sum()/WM[g3,0].sum(),'motel Gujarati',WM[(C==5)&gj,0].sum()/WM[C==5,0].sum())
for n,m in {'GA+AL+MS+LA+SC+TN':np.isin(s,[13,1,28,22,45,47])}.items(): one(n,m)
