import pandas as pd
b=pd.read_pickle('broad.pkl'); ip=pd.read_pickle('ipeds.pkl'); print([c for c in ip.columns]); u=ip[ip.INSTNM=='University of Virginia-Main Campus'].iloc[0]; uv=(100*u.EF2MORT/u.EFTOTLT,100*u.EFNRALT/u.EFTOTLT); print('UVA multi,intl',uv)
# school: year, one-race or US-broad, multi% (None if already broad), intl%, split Ch In Ko Vi Fi, zone
S={'CMU':(26,47.6,5.0,15.5,(44,38,7,3,2),'CMU'),'JHU':(26,51.2,None,9.7,(35,28,9,9,17),'JHU'),'Stanford':(26,49.9,None,13,(61,21,3,4,2),'Stanford'),'Stony Brook':(26,38.3,2.9,11.2,(62,23,4,1,5),'Stony Brook'),'Harvey Mudd':(26,37.2,7.4,13.9,None,None),'Rice':(26,35,6,10,(45,23,8,10,6),'Rice'),
'MIT':(26,33.3,6.8,10,(58,21,14,5,0),'Harvard/MIT'),'Harvard':(26,43.2*.85,None,15,(58,21,14,5,0),'Harvard/MIT'),'Cornell':(26,36.0,None,10.2,(59,29,4,0,1),'Cornell'),'Columbia':(26,39*.83,None,17,(67,22,4,1,0),'Columbia'),'USC':(26,24,7,19,(33,26,18,3,10),'USC'),'UIUC':(26,24.6,5.1,14.4,(40,27,11,5,5),'UIUC'),'Yale':(26,33,None,10,(33,38,15,12,0),'Yale'),'Duke':(26,30,3,11,None,'Duke'),'Princeton':(26,23,7.3,12.9,(38,15,11,19,10),'Princeton'),'Brown':(26,20.3,8.4,13,(45,15,16,6,1),'Brown'),'UVA':(26,21.4,uv[0],uv[1],(30,24,25,4,3),'UVA'),'Michigan':(26,20.2,6.2,4.9,(34,42,11,3,4),'Michigan'),'UNC':(26,26.3*.94,None,5.9,(30,46,1,14,2),'UNC')}
F={'Caltech':('caltech',None,'Caltech'),'Baruch':('cuny-bernard-m-baruch-college',None,None),'Case':('case-western-reserve-university',(29,47,8,1,0),'Case'),'Berkeley':('uc-berkeley',(38,28,13,10,6),'Berkeley'),'UCSD':('uc-san-diego',(33,23,5,21,11),'UCSD'),'UCR':('university-of-california-riverside',(40,19,12,14,9),'UCR'),'UCLA':('ucla',(32,16,18,15,7),'UCLA'),'UCD':('uc-davis',(42,12,10,12,13),'UCD'),'SJSU':('san-jose-state-university',(24,24,1,11,24),'SJSU'),'GT':('georgia-tech',(31,47,4,8,0),'GT'),'Penn':('upenn',(42,33,10,3,0),'Penn'),'NYU':('nyu',(57,24,14,2,0),'NYU'),'UT':('ut-austin',(39,34,5,8,3),'UT'),'UW':('uw',(33,23,7,13,12),'UW'),'Northwestern':('northwestern',(51,26,14,5,0),'Northwestern'),'Northeastern':('northeastern',(50,26,9,6,2),'NEU/BU'),'BU':('boston-university',(50,26,9,6,2),'NEU/BU'),'Emory':('emory',None,'Emory'),'Houston':('university-of-houston',(22,33,3,22,10),'Houston'),'UMD':('umd',(28,50,6,5,2),'UMD'),'Binghamton':('binghamton-university',(50,15,9,1,3),'Binghamton'),'Buffalo':('university-at-buffalo',(65,11,2,12,4),'Buffalo')}
import csv
for s,(f,sp,z) in F.items():
    d={r['field_id']:r['value'] for r in csv.DictReader(open(f'dl/n/qf/c/{f}.csv',encoding='utf-8-sig'))}; n=lambda k: float(d[k].replace(',','')); T=n('B.210')
    S[s]=(25,100*n('B.206')/T,100*n('B.208')/T,100*n('B.201')/T,sp,z)
S['Pitt']=(25,16.9,100*322/5876,100*152/5876,(23,42,21,8,1),'Pitt')
O=[]
for s,(y,a,m,i,sp,z) in S.items():
    r,mm=b[z] if z else ({'A':.46,'Chinese':.193,'Indian':.064,'Korean':.03,'Viet':.033},.43)
    us=a+(m*(mm+.85)/2 if m is not None else 0); ia=i*r['A']; g=[us*sp[j]/100+i*r.get(k,0) for j,k in enumerate(['Chinese','Indian','Korean','Viet','Filip'])] if sp else None
    O.append((us+ia,s,y,a,us,ia,g))
for t in sorted(O,reverse=True): print(f"{t[1]:13s} F{t[2]} total {t[0]:.0f} | published {t[3]:.1f} US broad {t[4]:.1f} intl {t[5]:.1f} |",[round(x) for x in t[6]] if t[6] else '-')
