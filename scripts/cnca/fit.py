import json,re,numpy as np
from collections import Counter
src=open('../w/six.py').read(); exec(src[:src.index("D=json.load")])
a={(x[0],x[1],x[4],x[3]) for f in('audt','de') for x in json.load(open(f'd_{f}.json'))}
print('people',len(a),'pinyin18',sum(x[0] in S for x in a))
# name, FSA regex, Chinese speakers, Cantonese share (2021 census)
R=[('Toronto (city)','M',227685,.46),('Markham','L3P|L3R|L3S|L6B|L6C|L6E|L3T',125905,.57),('Richmond Hill','L4B|L4C|L4E|L4S',50065,.46),('Mississauga','L4[T-Z]|L5',39910,.38),('Oakville','L6[HJKLM]',17790,.14),
('Vancouver (city)','V5[K-Z]|V6[A-T]|V6Z',124730,.63),('Richmond BC','V6[VWXY]|V7[ABCE]',92930,.49),('Burnaby','V5[ABCEGHJ]|V3N',63010,.45),('Coquitlam','V3[BCEJK]',25245,.39),('Surrey','V3[RSTVWXZ]|V4[ANP]|V1M',38555,.21),('West Vancouver','V7[STVW]',6835,.14),
('Calgary','T1Y|T2|T3',65980,.49),('Edmonton','T5|T6',42900,.50),('Montreal','H|J4|J3',81470,.29),('Ottawa','K1|K2',33415,.29),('Winnipeg','R2|R3',17935,.35),('Waterloo','N2',8805,.12),
('Scarborough*','M1',0,.55),('North York*','M2|M3',0,.40),('Vancouver West Side*','V6[JKLMNPRST]',0,.45),('Vancouver East*','V5[K-Z]',0,.80),('GTA*','M|L',0,.45),('Metro Vancouver*','V[3-7]',0,.48),('CANADA','.',1292640,.43)]
sc={}
for n,p,N,c in R:
    q=[x for x in a if re.match(p,x[2]) and x[0] in S]; k=Counter(x[0] for x in q); y=np.array([k[s] for s in S],float)
    x=fit(y,600); g=x[:,[0,2,3,4,5]]; g=g/g.sum(1,keepdims=True)*(1-c); lo,m,hi=np.percentile(g,[5,50,95],0); m=m/m.sum()*(1-c)
    print(f'{n:<22} n={len(q):<5} Cant {100*c:.0f} | '+' '.join(f'{o} {100*m[i]:.0f}({100*lo[i]:.0f}-{100*hi[i]:.0f})' for i,o in enumerate(['Fuj','Tw','SH','North','Inl'])),'| N',round(N*m[3]),'Inl',round(N*m[4]))
