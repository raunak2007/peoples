import json; from col import *
O=json.load(open('ucug.json')); ip=pd.read_pickle('ipeds.pkl'); G=['Chinese','Taiw','Indian','Korean','Viet','Filip','Pak/Bang','Japan','Hmong/Camb/Lao']
K={'Berkeley':600101,'Davis':611301,'Irvine':605924,'Los Angeles':603776,'Merced':604702,'Riverside':606520,'San Diego':607312,'Santa Barbara':608303,'Santa Cruz':608702}; P=[];Q=[];gg=[]
print('UC official, % of all UG, Asian Indian only')
for c,k in K.items():
    o=O[c]; t=ip[ip.INSTNM.str.contains('University of California-'+c)].EFTOTLT.iloc[0]
    f=[o.get('Chinese',0),o.get('Taiwanese',0),o.get('Asian Indian',0),o.get('Korean',0),o.get('Vietnamese',0),o.get('Filipino',0),o.get('Pakistani',0)+o.get('Bangladeshi',0),o.get('Japanese',0),o.get('Hmong',0)+o.get('Cambodian',0)+o.get('Laotian',0)]; f=np.array(f,float)
    print(c,'EI',o.get('East Indian'),'AI',o.get('Asian Indian'),dict(zip(G,(100*f/t).round(1))))
    x=U[(U.k==k)&(U.SCH==2)&U['as']]
    if len(x)>=150: v=np.array([x[w][x.g==g].sum() for g in G]); P+=list(100*f/f.sum()); Q+=list(100*v/v.sum()); gg+=G
P,Q,gg=np.array(P),np.array(Q),np.array(gg); print('corr %.2f MAE %.1f'%(np.corrcoef(P,Q)[0,1],abs(P-Q).mean()),{g:round((Q-P)[gg==g].mean(),1) for g in G})
A={'Stony Brook':(['Stony Brook University'],3603304),'Georgia Tech':(['Georgia Institute of Technology-Main Campus'],1301406),'Rice':(['Rice University'],4804603),'Cornell':(['Cornell University'],3602300),'USC':(['University of Southern California'],603746),'Maryland':(['University of Maryland-College Park'],2401101),'UIUC':(['University of Illinois Urbana-Champaign'],1701901),'UW':(['University of Washington-Seattle Campus'],5323317),'UVA':(['University of Virginia-Main Campus'],5154001),'Michigan':(['University of Michigan-Ann Arbor'],2602702),'UNC':(['University of North Carolina at Chapel Hill'],3701400),'Stanford':(['Stanford University'],608515),'Northwestern':(['Northwestern University'],1703107),'WashU':(['Washington University in St Louis'],2901905),'Binghamton':(['Binghamton University'],3602201),'Columbia(+Barnard)':(['Columbia University in the City of New York','Barnard College'],3604109),'Buffalo':(['University at Buffalo'],3601202),'SJSU':(['San Jose State University'],608519),'Harvard+MIT':(['Harvard University','Massachusetts Institute of Technology'],2500611),'Penn+Drexel':(['University of Pennsylvania','Drexel University'],4203229),'UT Austin':(['The University of Texas at Austin'],4805306),'Rutgers NB':(['Rutgers University-New Brunswick'],3400906),'UT Dallas':(['The University of Texas at Dallas'],4802309),'Hawaii Manoa':(['University of Hawaii at Manoa'],1500304),'Cal Poly SLO':(['California Polytechnic State University-San Luis Obispo'],607901),'NYU':(['New York University'],3604121),'BU+NEU':(['Boston University','Northeastern University'],2500801),'Duke':(['Duke University'],3701301),'CMU':(['Carnegie Mellon University'],4201701)}
nr=pd.read_pickle('near.pkl')
for n,(I,k) in A.items():
    z=ip[ip.INSTNM.isin(I)]; ctl=z.CONTROL.iloc[0]; T=z.EFTOTLT.sum(); asp=100*z.EFASIAT.sum()/T; b=nr[(nr.k==k)&((nr.CONTROL==1)==(ctl==1))]; dom=100*T/b.EFTOTLT.sum()
    x=U[(U.k==k)&(U.SCH==(2 if ctl==1 else 3))&(U.CIT<5)]; a=x[x['as']]; nmd=a[a.g.isin(G)]; W=nmd[w].sum()
    if len(nmd)<30: print(n,'too few',len(nmd)); continue
    ne=W**2/(nmd[w].astype(float)**2).sum()/1.3; s={}
    for g in G: p=nmd[w][nmd.g==g].sum()/W; s[g]=(100*p,164.5*np.sqrt(max(p*(1-p),.02)/ne))
    print(f"{n:18s} UG {T:.0f} Asian {asp:.0f}% dom {dom:.0f} named {100*W/a[w].sum():.0f}% n{len(nmd)} census asian {100*a[w].sum()/x[w].sum():.0f} vs dom {100*z.EFASIAT.sum()/(T-z.EFNRALT.sum()):.0f} |",' '.join(f'{g} {v[0]:.0f}±{v[1]:.0f}' for g,v in s.items()), '| others:' if dom<90 else '', '; '.join(f'{r.INSTNM[:28]} {r.EFTOTLT:.0f}' for r in b[~b.INSTNM.isin(I)].sort_values('EFTOTLT',ascending=False).head(3).itertuples()) if dom<90 else '')
