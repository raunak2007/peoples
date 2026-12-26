import json,glob,csv,numpy as np,pandas as pd
from collections import Counter,defaultdict
ns={}; src=open('six.py').read(); exec(src[:src.index("D=json.load")],ns); fit=ns['fit']; S=ns['S']
R=[f'PWGTP{i}' for i in range(1,81)]
d=pd.concat([pd.read_pickle(f) for f in glob.glob('st/*.pkl')]); d['P']=d.STATE.astype(int)*100000+d.PUMA.astype(int)
C=defaultdict(Counter)
for r in csv.DictReader(open('../dl2/t2p.txt',encoding='utf-8-sig')): C[int(r['STATEFP']+r['PUMA5CE'])][r['STATEFP']+r['COUNTYFP']]+=1
d['c']=d.P.map({p:c.most_common(1)[0][0] for p,c in C.items()})
def cant(x):
    a=x[x.LANP==2050];b=x[x.LANP.isin([2000,2050])]; e=a.PWGTP.sum()/b.PWGTP.sum(); r=a[R].sum().values/b[R].sum().values; return e,1.645*np.sqrt(4/80*((r-e)**2).sum()),len(b)
co=lambda *f:d[d.c.isin(f)]; pu=lambda *p:d[d.P.isin([600000+q for q in p])]
D=json.load(open('dre.json')); K,Y=D['county'],D['city']; n1=json.load(open('npi.json')); a=json.load(open('npi2.json')); b=json.load(open('npi3.json')); tx=json.load(open('../sn/tx.json')); ck=json.load(open('cook.json'))
v=lambda t,k:[t[k].get(s,0) for s in S]; add=lambda *x:[sum(i) for i in zip(*x)]
bos=[62,416,213,531,504,305,250,421,141,114,49,33,17,17,125,126,52,46]
sgv=add(*[v(Y,c) for c in('ARCADIA','MONTEREY PARK','SAN GABRIEL','ALHAMBRA','ROWLAND HEIGHTS','TEMPLE CITY','SAN MARINO')])
# name: speakers rows, names, homeowner Fujian share of non-Cantonese (or None)
import sys; sys.path.insert(0,'~/oss/peoples/scripts'); import foochow_surnames as fs
import re
P=ns['P']; X=S[8:]; M=json.load(open('more.json')); own=json.load(open('../sn/own.json')); th=json.load(open('three.json')); hc=json.load(open('hc.json')); n4=json.load(open('npi4.json')); col=json.load(open('collin.json'))
m10=lambda k,b=None:[(sum(M[f'{k}|{s}'].values()) if b is None else M[f'{k}|{s}'].get(b,0)) for s in X]
FC='Bethel Bridgeport Brookfield Danbury Darien Easton Fairfield Greenwich Monroe New_Canaan New_Fairfield Newtown Norwalk Redding Ridgefield Shelton Sherman Stamford Stratford Trumbull Weston Westport Wilton'.replace('_','~').split()
NH='Ansonia Beacon~Falls Bethany Branford Cheshire Derby East~Haven Guilford Hamden Madison Meriden Middlebury Milford Naugatuck New~Haven North~Branford North~Haven Orange Oxford Prospect Seymour Southbury Wallingford Waterbury West~Haven Wolcott Woodbridge'.split()
cl=lambda L:{t.replace('~',' ').upper() for t in L}
ctn=lambda L:[sum(n for t,n in M[f'ct|{s}'].items() if t.upper().strip() in cl(L)) for s in S]
mh=[own['NYC'].get('1',{}).get(s,0) for s in S[:8]]
def go(name,x,y,f,homes):
    c,m,n=cant(x); keep=[i for i in range(18) if not(homes and S[i]=='SUN')]; y=np.array(y,float)[keep]
    r=np.random.default_rng(0); A=P[:,keep]*np.exp(r.normal(0,.2,(400,6,len(keep)))); g=ns['nn'](A,r.poisson(np.maximum(y,.3),(400,len(y)))+.3); g=g/g.sum(1,keepdims=True); tw=np.median(g[:,2]); g=g[:,[0,3,4,5]]
    if f is not None: h=g[:,1:]/np.maximum(g[:,1:].sum(1,keepdims=True),1e-9); g=np.hstack([np.full((400,1),f/(1-c)),h*(1-f/(1-c))])
    else: g=g/g.sum(1,keepdims=True)
    md=np.median(g,0); 
    if f is None: md/=md.sum()
    else: md[1:]*=(1-md[0])/md[1:].sum()
    q=np.percentile(g,[5,95],0)*(1-c)*100; md=md*(1-c)*100
    print(f"{name:28s} n={n:5d} names={int(y.sum()):6d} | {c*100:3.0f}±{m*100:.0f} "+' '.join(f'{md[i]:3.0f}({q[0,i]:.0f}-{q[1,i]:.0f})' for i in range(4)))
print('homes; Fujian fixed at PR share')
for a in [('Queens',co('36081'),list(fs.COUNTIES['Queens County, NY'])+m10('nyc','4'),.381),('Brooklyn',co('36047'),list(fs.COUNTIES['Kings County, NY'])+m10('nyc','3'),.197),('Staten Island',co('36085'),list(fs.COUNTIES['Richmond County, NY'])+m10('nyc','5'),.26),
 ('Suffolk NY',co('36103'),list(fs.COUNTIES['Suffolk County, NY'])+m10('nySuffolk'),.193),('Westchester',co('36119'),list(fs.COUNTIES['Westchester County, NY'])+m10('nyWestchester'),.137),('Philadelphia',co('42101'),list(fs.COUNTIES['Philadelphia County, PA'])+m10('phl'),.419),
 ('Fairfield CT',co('09001'),ctn(FC),.215),('New Haven CT',co('09009'),ctn(NH),.198),('Wake',co('37183'),list(fs.COUNTIES['Wake County, NC'])+m10('wake'),.134),('Broward',co('12011'),list(fs.COUNTIES['Broward County, FL'])+m10('fl16'),.094),
 ('Boston',co('25025'),bos,.013),('Chicago',co('17031'),ck['last'],.056)]: go(*a,True)
c,_,_=cant(co('12095')); go('Orlando',co('12095'),[sum(th[f'fl58h|{s}'].values()) for s in S[:8]]+m10('fl58'),.24*(1-c),True)
print('manhattan homes',mh); 
x=co('36061'); c,_,_=cant(x); 
# Manhattan: PR scales Cantonese by .8
go('Manhattan (C before x.8)',x,mh+m10('nyc','1'),.2,True)
print('homes; Fujian fitted'); hh=[sum(hc[s].values()) for s in S[:8]]+m10('harris')
go('Harris homes',co('48201'),hh,None,True); go('Collin homes',co('48085'),col,None,True)
print('fs.fit nonCant: Harris',fs.fit(hh[:8])[1].round(3),'Collin',fs.fit(col[:8])[1].round(3))
print('registry')
go('Dallas metro registry',co('48113','48085','48121','48439'),n4['Dallas area'],None,False); go('Dallas+Collin area canto',co('48113','48085'),n4['Dallas area'],None,False)
dc=[tx[s].get('DALLAS',0)+tx[s].get('COLLIN',0) for s in S]; go('Dallas+Collin licences',co('48113','48085'),dc,None,False)
nj=d[d.STATE==34]; al=add(*[n4[k] for k in('NJ north','NJ central','NJ south')])
go('NJ state',nj,al,None,False); go('NJ north',co('34003','34017','34013','34027','34031','34037','34039','34023'[:0] or '34003'),n4['NJ north'],None,False); go('NJ central',co('34023','34035','34025','34021','34019','34029'),n4['NJ central'],None,False); go('NJ south',co('34007','34005','34015','34001','34011','34033','34009'),n4['NJ south'],None,False)
for k,n in(('34003','Bergen'),('34017','Hudson'),('34013','Essex'),('34023','Middlesex'),('34035','Somerset'),('48113','Dallas Co'),('48085','Collin'),('48121','Denton'),('48439','Tarrant')): print(n,'%.0f±%.0f n=%d'%tuple([100,100,1][i]*w for i,w in enumerate(cant(co(k)))))
