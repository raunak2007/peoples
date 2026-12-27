import pandas as pd,numpy as np,glob,csv
from collections import defaultdict,Counter
rd=lambda p,g:pd.concat([pd.read_pickle(f) for f in glob.glob(g)],ignore_index=True)
car=lambda a:(a>=300)&(a<=336); afr=lambda a:(a>=400)&(a<599)
def ados(d): a,b=d.ANC1P,d.ANC2P; return (d.RAC1P==2)&(d.HISP==1)&(d.POBP<60)&~(car(a)|car(b)|afr(a)|afr(b))
e=rd(0,'edu/*.pkl'); e=e[ados(e)].reset_index(drop=True); e['w']=e.PWGTP.astype(float); e['st']=e.k//100000; e['ba']=e.SCHL>=21; e['gr']=e.SCHL>=22
h=rd(0,'../inc/al/*.pkl')
for c in ['ANC1P','ANC2P','POBP','RAC1P','HISP','AGEP','inc','WGTP','k']: h[c]=pd.to_numeric(h[c],errors='coerce')
h=h[h.inc.notna()&(h.WGTP>0)]; h=h[ados(h)].reset_index(drop=True); h['st']=h.k//100000
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); Q=defaultdict(Counter)
for a,b,c,p in R: Q[int(a+p)][a+b]+=1
cty={z:c.most_common(1)[0][0] for z,c in Q.items()}; e['c']=e.k.map(cty); h['c']=h.k.astype(int).map(cty)
def ba(m,col='ba'):
    w=e.w[m].to_numpy(); p=np.average(e[col][m],weights=w); ne=w.sum()**2/(w**2).sum()/1.6; return f'{100*p:.0f}±{164.5*np.sqrt(p*(1-p)/ne):.0f}'
def inc(m):
    x,w=h.inc[m].to_numpy(),h.WGTP[m].to_numpy(float); o=np.argsort(x); x,w=x[o],w[o]; c=w.cumsum()/w.sum(); ne=w.sum()**2/(w**2).sum()/1.2; t=.8225/np.sqrt(ne); g=lambda p:x[min(len(x)-1,np.searchsorted(c,p))]/1000
    return f'{g(.5):.0f}k({g(max(.5-t,0)):.0f}-{g(min(.5+t,1)):.0f})'
A=pd.concat([pd.read_pickle(f) for f in glob.glob('edu/*.agg')]).groupby(level=[0,1,2,3]).sum()
for wh in(True,False):
    for mv in(True,False): t=A[wh][mv].groupby(level=1).sum(); print('white' if wh else 'nonwhite US-born','moved' if mv else 'stayed','25+ BA %.1f'%(100*t[True]/t.sum()))
t=A.groupby(level=[1,3]).sum(); print('all US-born moved %.1f stayed %.1f'%(100*t[True][True]/t[True].sum(),100*t[False][True]/t[False].sum()))
mv=e.POBP!=e.st; print('ADOS 25+: all',ba(e.w>0),'moved',ba(mv),'stayed',ba(~mv),'| share moved',round(100*e.w[mv].sum()/e.w.sum()),'| grad moved',ba(mv,'gr'),'stayed',ba(~mv,'gr'))
for lo,hi in((25,44),(45,64),(65,120)): g=e.AGEP.between(lo,hi); print(' age',lo,hi,'moved',ba(mv&g),'stayed',ba(~mv&g))
print('\nstates: moved-in BA, native BA, share moved')
for s,n in e.groupby('st').size().sort_values(ascending=False).items():
    m=e.st==s
    if (m&mv).sum()>=250: print(int(s),'moved',ba(m&mv),'native',ba(m&~mv),'share',round(100*e.w[m&mv].sum()/e.w[m].sum()),'n',(m&mv).sum())
M={'Atlanta':('13121 13089 13067 13135 13063 13151 13097 13113 13057 13117 13077 13045 13247 13217',[13]),'  Fulton':('13121',[13]),'  DeKalb':('13089',[13]),'  Cobb':('13067',[13]),'  Gwinnett':('13135',[13]),'  Clayton':('13063',[13]),'  Henry':('13151',[13]),'  Douglas':('13097',[13]),
'Houston':('48201 48157 48339 48039 48167',[48]),'Dallas-FW':('48113 48439 48085 48121 48139 48257 48251',[48]),'Austin':('48453 48491 48209',[48]),'DC area':('11001 24033 24031 24017 51059 51013 51510 51107 51153',[11,24,51]),'Charlotte':('37119 37025 37071 37179 45091',[37,45]),'Raleigh-Durham':('37183 37063',[37]),'Miami-FtL':('12086 12011 12099',[12]),'Orlando':('12095 12097 12117',[12]),'Tampa':('12057 12103 12101',[12]),'Nashville':('47037 47149 47187 47165',[47]),'Phoenix':('04013',[4]),'Las Vegas':('32003',[32]),'Los Angeles':('06037',[6]),'Bay Area':('06001 06013 06075 06081 06085',[6]),'NYC':('36005 36047 36061 36081 36085',[36]),'Chicago':('17031 17043 17197 17097',[17]),'Detroit':('26163 26125 26099',[26]),'Philadelphia':('42101 42045 42091 34007 34005',[42,34]),'Memphis':('47157 28033 05035',[47,28,5]),'New Orleans':('22071 22051 22103',[22]),'St. Louis':('29189 29510 17163',[29,17]),'Cleveland':('39035',[39]),'Baltimore':('24510 24005 24027 24003',[24])}
print('\nmetros: share from elsewhere | BA 25+ native, moved | BA 25-44 native,moved | HH inc <65 native, moved | inc BA+? n')
for n,(cs,sts) in M.items():
    cs=cs.split(); m=e.c.isin(cs); nt=e.POBP.isin(sts); y=e.AGEP<45; hm=h.c.isin(cs)&(h.AGEP<65); hn=h.POBP.isin(sts)
    print(n.ljust(15),'moved',round(100*e.w[m&~nt].sum()/e.w[m].sum()),'| BA',ba(m&nt),ba(m&~nt),'| 25-44',ba(m&nt&y),ba(m&~nt&y),'| inc',inc(hm&hn),inc(hm&~hn),(m&nt).sum(),(m&~nt).sum())
at=e.c.isin(M['Atlanta'][0].split()); T=e.w[at].sum(); print('\nAtlanta by birth state')
for s in e[at].groupby('POBP').w.sum().sort_values(ascending=False).index[:16]: m=at&(e.POBP==s); hh=h.c.isin(M['Atlanta'][0].split())&(h.POBP==s)&(h.AGEP<65); print(int(s),f'{100*e.w[m].sum()/T:.1f}%','BA',ba(m),'inc',inc(hh),m.sum(),hh.sum())
