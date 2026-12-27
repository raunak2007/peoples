import pandas as pd,numpy as np,glob,csv,json
from collections import defaultdict,Counter
d=pd.concat([pd.read_pickle(f) for f in glob.glob('ea/*.pkl')],ignore_index=True); d['st']=d.k//100000
R=csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')); next(R); Q=defaultdict(Counter)
for a,b,c,p in R: Q[int(a+p)][a+b]+=1
d['c']=d.k.map({z:c.most_common(1)[0][0] for z,c in Q.items()}); P={int(z):v[0] for z,v in json.load(open('../ci/pu.json')).items()}
def ba(m):
    x=d[m]; W=x.w.sum()
    if not W: return '-'
    p=x.w[x.ba].sum()/W; ne=W**2/x.w2.sum()/1.6; return f'{100*p:.0f}±{164.5*np.sqrt(p*(1-p)/ne):.1f}'
def line(n,m,sts=None):
    nt=(d.b==d.st) if sts is None else d.b.isin(sts); ab=d.b==99; o=~nt&~ab; T=d.w[m].sum(); s=lambda q:f'{100*d.w[m&q].sum()/T:.0f}'; y=d.ag==0
    print(n[:62].ljust(62),'share loc/oos/abroad',s(nt),s(o),s(ab),'| BA all',ba(m),'loc',ba(m&nt),'oos',ba(m&o),'abr',ba(m&ab),'| 25-44',ba(m&nt&y),ba(m&o&y),'| white',ba(m&nt&d.wh),ba(m&o&d.wh),'n',d.n[m&nt].sum(),d.n[m&o].sum())
line('US',d.w>0)
M={'San Diego':('06073',[6]),'Pittsburgh':('42003 42005 42007 42019 42051 42125 42129',[42]),' Allegheny Co':('42003',[42]),'Los Angeles':('06037 06059',[6]),'SF-Oakland':('06001 06013 06041 06075 06081',[6]),'San Jose':('06085',[6]),'Sacramento':('06067 06061 06113 06017',[6]),'Inland Empire':('06065 06071',[6]),'Seattle':('53033 53053 53061',[53]),'Portland':('41051 41067 41005 53011',[41,53]),'Denver':('08031 08005 08059 08001 08035 08014',[8]),'Phoenix':('04013 04021',[4]),'Las Vegas':('32003',[32]),'Salt Lake':('49035',[49]),'Austin':('48453 48491 48209',[48]),'Dallas-FW':('48113 48439 48085 48121 48139 48257 48251',[48]),'Houston':('48201 48157 48339 48039 48167',[48]),'San Antonio':('48029 48091 48187',[48]),'Atlanta':('13121 13089 13067 13135 13063 13151 13097 13113 13057 13117 13077 13045 13247 13217',[13]),'Charlotte':('37119 37025 37071 37179 45091',[37,45]),'Raleigh-Durham':('37183 37063 37135',[37]),'Nashville':('47037 47149 47187 47165',[47]),'Miami':('12086 12011 12099',[12]),'Tampa':('12057 12103 12101',[12]),'Orlando':('12095 12097 12117',[12]),'DC area':('11001 24033 24031 24017 24021 51059 51013 51510 51107 51153',[11,24,51]),'Baltimore':('24510 24005 24027 24003',[24]),'Philadelphia':('42101 42045 42091 42029 42017 34007 34005 34015',[42,34]),'NYC 5 boroughs':('36005 36047 36061 36081 36085',[36]),'Boston':('25025 25017 25021 25009',[25]),'Chicago':('17031 17043 17197 17097 17089 17111',[17]),'Detroit':('26163 26125 26099',[26]),'Cleveland':('39035 39093 39085 39103',[39]),'Columbus':('39049 39041',[39]),'Cincinnati':('39061 39017 39025 39165 21117 21037 21015',[39,21]),'Indianapolis':('18097 18057 18063 18081',[18]),'St. Louis':('29189 29510 29183 17163 17119',[29,17]),'Kansas City':('29095 29047 20091 20209',[29,20]),'Minneapolis':('27053 27123 27003 27037 27163',[27]),'Milwaukee':('55079 55133',[55]),'New Orleans':('22071 22051 22103',[22]),'Buffalo':('36029 36063',[36])}
print()
for n,(cs,s) in M.items(): line(n,d.c.isin(cs.split()),s)
print('\nstates')
for s in sorted(d.st.unique()): line(str(s),d.st==s)
for c in('06073','42003'):
    print('\nPUMAs',c)
    for k in sorted(d.k[d.c==c].unique()): line(f'{k} '+str(P.get(k,'?')),d.k==k)
for n in('San Diego','Pittsburgh'):
    m=d.c.isin(M[n][0].split()); print('\norigins',n)
    for b in d[m&(d.b<60)&(d.b!=M[n][1][0])].groupby('b').w.sum().sort_values(ascending=False).index[:10]: print(b,f'{100*d.w[m&(d.b==b)].sum()/d.w[m].sum():.1f}%',ba(m&(d.b==b)))
