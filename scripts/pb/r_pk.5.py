from reg import *; M.lam=.5
G=load('pk_gadm.csv'); N={a.replace('Z06.1.1','PAK.1.1').replace('Z06.6.1','PAK.6.1'):b for a,b,_,_ in gz('pak2.zip')}
R={'AJK':'AzadKashmir','Potohar':'Rawalpindi Islamabad','Gujranwala div':'Gujranwala','Lahore':'Lahore','Faisalabad-Sargodha':'Faisalabad Sargodha','South Punjab':'Multan Bahawalpur DeraGhaziKhan','Karachi/Sindh':'Karachi Hyderabad Sukkur Larkana MirpurKhas RannofKutch','KP/Hazara':'Bannu DeraIsmailKhan F.A.T.A. Hazara Kohat Malakand Mardan Peshawar'}
org={k[1]:lab(N[k[1]],R,'Other') for k in G if k[0]=='PK'}
org={k:v for k,v in org.items() if v!='Other'}; grp={k:'o' for k in N if k not in org}
print('AJK ties',[N[f] for f,_ in sorted(((k[1],v.get('PAK.1.1_1',0)) for k,v in G.items() if k[0]=='PK' and k[1]!='PAK.1.1_1'),key=lambda x:-x[1])[:3]])
m=M(G,'PK',org,grp)
gb=[(a,shape0) for a,_,_,shape0 in gz('g41_GBR.zip',True)]; t=STRtree([s for _,s in gb]); uk=[]
nm={}
for f in json.load(open('gb_GBR.json'))['features']:
    p=shape(f['geometry']).buffer(0).representative_point()
    for i in t.query(p):
        if gb[i][1].contains(p): nm[f['properties']['shapeName']]=gb[i][0]
from collections import Counter
C=Counter(nm.values())
uk=[(n+('' if C[nm.get(n)]==1 else f' [{C[nm.get(n)]} areas]'),('GB',nm.get(n))) for n in 'Bradford;Birmingham;Manchester;Kirklees;Leeds;Luton;Slough;Glasgow City;Redbridge;Newham;Waltham Forest;Rochdale;Oldham;Pendle;Blackburn with Darwen;Bolton;Sheffield;Nottingham;Peterborough;Buckinghamshire;Derby;Hounslow;Ealing;Croydon;Cardiff;Bury;City of Edinburgh;Calderdale'.split(';')]
show(m,'PAKISTAN',uk+cty('USA',US+['Kings/NewYork','Baltimore/Maryland','Sacramento/California','SanJoaquin/California','Richmond/NewYork','PrinceWilliam/Virginia'])+cty('CAN',['Peel','Toronto','York/Ontario','Halton','GreaterVancouver'])+[('Calgary',('CA',[a for a,n,p,_ in gz('g41_CAN.zip') if n=='DivisionNo.6' and p=='Alberta'][0]))]+cty('AUS',['Blacktown','Wyndham']),30)
