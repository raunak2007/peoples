import pandas as pd,numpy as np,glob,csv
from collections import Counter,defaultdict
import json
nm={int(k):v for k,v in json.load(open('pn.json')).items()}
Q=defaultdict(Counter)
for r in csv.reader(open('../reddy/tp.txt',encoding='utf-8-sig')):
    if r[0].isdigit(): Q[int(r[0])*100000+int(r[3])][r[0]+r[1]]+=1
cty={k:c.most_common(1)[0][0] for k,c in Q.items()}
d=pd.concat([pd.read_pickle(f) for f in glob.glob('nop/*.pkl')],ignore_index=True); d['c']=d.k.map(cty); w='PWGTP'
G={'Chinese':(43,4000,(706,707,716)),'Taiwanese':(44,4005,(782,)),'Indian':(38,4015,(615,620,650,618)),'Filipino':(45,4008,(720,)),'Japanese':(48,4002,(740,)),'Korean':(49,4003,(750,)),'Vietnamese':(57,4014,(785,)),'Pakistani':(54,4019,(680,)),'Bangladeshi':(39,4016,(603,)),'Hmong':(46,4001,(768,)),'Cambodian':(42,4007,(703,)),'Laotian':(50,4010,(765,))}
us=d.CIT<=3; al=(d.RAC1P==6)&(d.HISP==1)
def st(x):
    W=x[w].sum(); ne=W**2/(x[w]**2).sum()/2; f=lambda s:100*x[w][x.NOP.isin(s)].sum()/W; q=f([1,5,7])/100; return f'{100*q:.0f}±{164.5*np.sqrt(max(q*(1-q),.25/ne)/ne):.0f}',f'two {f([1]):.0f} mix {f([2,3]):.0f} imm {f([4,6,8]):.0f} kids {W/1e3:.1f}k n{len(x)}',100*q
sel={}
for g,(a,b,an) in G.items():
    m=((d.RAC2P19==a)|(d.RAC2P24==b)) if a else al&(d.ANC1P.isin(an)|d.ANC2P.isin(an)); m=m&(d.HISP==1); an_=d.ANC1P.isin(an)|d.ANC2P.isin(an); sel[g]=(m&us,(m|an_)&us)
    print(g,'ALONE',*st(d[m])[:2],'| US-born kids',*st(d[m&us])[:2],'| incl mixed USborn',*st(d[(m|an_)&us])[:2])
MET={'Bay':'06001 06013 06041 06075 06081 06085','LA/OC':'06037 06059','San Diego':'06073','Sacramento':'06067 06061 06113','Inland Emp':'06065 06071','Central Val':'06019 06029 06077 06099 06107 06047','Hawaii':'15003 15001 15007 15009','NYC':'36005 36047 36061 36081 36085','NYC suburbs':'36059 36103 36119','N/C Jersey':'34003 34013 34017 34023 34025 34027 34031 34035 34039 34021','Boston':'25017 25021 25025 25009 25027','Philly':'42101 42045 42091 42029 42017 34005 34007','DC':'11001 24031 24033 24017 24021 51013 51059 51107 51153 51510 24027','Chicago':'17031 17043 17089 17097 17111 17197','Detroit':'26099 26125 26161 26163','Minneapolis':'27053 27123 27003 27037 27163 27139','Atlanta':'13067 13089 13121 13135 13117 13057','Houston':'48201 48157 48339 48039 48167','Dallas':'48113 48085 48121 48439','Austin':'48453 48491','Seattle':'53033 53053 53061','Portland':'41051 41067 41005 53011','Las Vegas':'32003','Phoenix':'04013','Miami/S.FL':'12086 12011 12099','Orlando/Tampa':'12095 12057 12103 12117'}
for g in ['Chinese','Taiwanese','Indian','Filipino','Japanese','Korean','Vietnamese','Pakistani','Bangladeshi','Hmong','Cambodian','Laotian']:
    x=d[sel[g][0]]; print('\n##',g); R=[]
    for n,c in MET.items():
        y=x[x.c.isin(c.split())]
        if len(y)>=60: s=st(y); R.append((s[2],n,s[0],s[1]))
    for r in sorted(R,reverse=True): print('  ',*r[1:])
    y=x[~x.c.isin(' '.join(MET.values()).split())]; print('   rest of US',*st(y)[:2])
    R=[]
    for k,y in x.groupby('k'):
        if len(y)>=45: s=st(y); R.append((s[2],nm.get(k,k),s[0],s[1]))
    print('  PUMA top of',len(R)); [print('    ',*[str(z)[:105] for z in r[1:]]) for r in sorted(R,key=lambda r:-r[0])[:7]]
