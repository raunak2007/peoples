import sys; from reg import *; M.lam=.3
w=sys.argv[1]
BGD={a:(b,c) for a,b,c,_ in gz('BGD2.zip')}
BR={'Sylhet':'Sylhet Maulvibazar Habiganj Sunamganj','Comilla':'Comilla Chandpur Brahamanbaria Brahmanbaria Cumilla','Noakhali-Feni':'Noakhali Feni Lakshmipur','Chittagong':"Chittagong Chattogram Cox'SBazar Coxsbazar Bandarban Khagrachhari Rangamati",'Dhaka city area':'Dhaka Gazipur Narayanganj','S.Dhaka':'Shariatpur Shariatpur Madaripur Faridpur Gopalganj Rajbari Munshiganj Manikganj'}
KR={'Malabar':'Kasaragod Kasargod Kannur Wayanad Kozhikode Malappuram','Palakkad-Thrissur':'Palakkad Thrissur','Ernakulam-Kottayam-Idukki':'Ernakulam Kottayam Idukki','Pathanamthitta-Alappuzha':'Pathanamthitta Alappuzha Alapuzha','Kollam-TVM':'Kollam Thiruvananthapuram'}
WR={'Kolkata':'Kolkata','Howrah-Hooghly':'Haora Hugli','24 Parganas':'North24Parganas South24Parganas','Southwest':'Bankura Barddhaman Birbhum PashchimMedinipur PurbaMedinipur Puruliya','Nadia-Murshidabad':'Nadia Murshidabad','Darjeeling':'Darjiling','Rest of north':'Alipurduar DakshinDinajpur Jalpaiguri KochBihar Maldah UttarDinajpur'}
def mk(S,own,org,nui):
    m=M(S,own,org,{}); N=defaultdict(list)
    for (c,i),n in nui.items():
        if (c,i) in S and i not in org: N[n].append([S[(c,i)].get(d,0) for d in m.O])
    m.A=np.c_[(m.K,)+tuple(np.mean(v,0) for v in N.values())]; return m
def avg(S,cs):
    out=[]
    for c in cs:
        ks=[k for k in S if k[0]==c]; D=defaultdict(float)
        for k in ks:
            for d,v in S[k].items(): D[d]+=v/len(ks)
        if ks: S[('avg',c)]=D; out.append((c+' avg',('avg',c)))
    return out
GB=gbn('GBR'); uk=lambda s:[(n,('GB',GB.get(n))) for n in s.split(';')]
IT=lambda S,ns:[(b,('IT',a)) for a,b,_,_ in gz('g41_ITA.zip') if b in ns]
if w=='bd':
    S=load('bd_gadm.csv'); nui={('IN',k):v[1] for k,v in IN.items()}
    pl=cty('USA','Queens/NewYork;Bronx/NewYork;Kings/NewYork;Nassau/NewYork;Erie/NewYork;Wayne/Michigan;Macomb/Michigan;Passaic/NewJersey;Atlantic/NewJersey;Middlesex/NewJersey;Philadelphia/Pennsylvania;Delaware/Pennsylvania;Fairfax/Virginia;Dallas/Texas;Harris/Texas;LosAngeles/California;DeKalb/Georgia;PalmBeach/Florida;Hartford/Connecticut;SantaClara/California'.split(';'))+cty('CAN',['Toronto','Peel','Montreal'])+cty('AUS',['Canterbury-Bankstown','Campbelltown/NewSouthWales'])+IT(S,('Roma','Venezia','Milano','Vicenza','Palermo','Napoli','Bologna','MonzaandBrianza','Treviso','Ancona','Gorizia','Brescia'))+avg(S,['AE','SA','OM','MY'])
    show(mk(S,'BD',{k:lab(v[0],BR,'Rest (north/west)') for k,v in BGD.items()},nui),'BANGLADESH',pl)
if w=='bduk':
    S=load('bd_gb.csv'); g={x['properties']['shapeID']:x['properties']['shapeName'] for x in json.load(open('gb_BGD.json'))['features']}; o={k:lab(n.replace(' ',''),BR,'Rest (north/west)') for k,n in g.items()}
    print(Counter(o.values()) if 0 else {r:[g[k] for k in o if o[k]==r] for r in set(o.values())})
    show(mk(S,'BD',o,{('IN',k):v[1] for k,v in GST.items()}),'BANGLADESH UK',uk('Tower Hamlets;Newham;Camden;Westminster;Redbridge;Enfield;Luton;Birmingham;Sandwell;Oldham;Rochdale;Tameside;Bradford;Burnley;Cardiff;Portsmouth;Newcastle upon Tyne;Bedford;Northampton;Swindon'))
if w=='kl':
    S=load('kl_gadm.csv'); org={k:lab(v[0],KR) for k,v in IN.items() if v[1]=='Kerala'}; S={k:v for k,v in S.items()}; S=defaultdict(dict,S)
    pl=cty('USA','Cook/Illinois;Dallas/Texas;Collin/Texas;Harris/Texas;FortBend/Texas;Rockland/NewYork;Queens/NewYork;Nassau/NewYork;Westchester/NewYork;Philadelphia/Pennsylvania;Bergen/NewJersey;Middlesex/NewJersey;Hillsborough/Florida;Broward/Florida;SantaClara/California;Alameda/California;King/Washington;LosAngeles/California;Oakland/Michigan;Gwinnett/Georgia'.split(';'))+cty('CAN',['Toronto','Peel','Waterloo'])+cty('AUS',['Casey','Hume','Blacktown','Stirling'])+[(b+' IE',('IE',k[1])) for k,b in []]+avg(S,['AE','SA','OM','MY','IE','NZ','IT','DE'])
    show(mk(S,'IN',org,{('IN',k):v[1] for k,v in IN.items()}),'KERALA',pl)
if w=='kluk':
    S=load('kl_gb.csv'); org={k:lab(v[0].replace(' ',''),KR) for k,v in GST.items() if v[1]=='Kerala'}; print({GST[k][0]:v for k,v in org.items()})
    show(mk(S,'IN',org,{('IN',k):v[1] for k,v in GST.items()}),'KERALA UK',uk('Newham;Redbridge;Croydon;Hounslow;Harrow;Havering;Leicester;Birmingham;Coventry;Manchester;Liverpool;Stoke-on-Trent;Bristol, City of;Cardiff;Belfast;Basildon;Southend-on-Sea;Watford'))
if w=='wb':
    S=load('wb.csv'); B=load('kl_gadm.csv')
    for k,v in B.items():
        if k[0] in('BD','NP'): S[k]=v
    org={k:lab(v[0],WR) for k,v in IN.items() if 'Bengal' in v[1]}; nui={('IN',k):v[1] for k,v in IN.items()}; nui.update({('BD',k):'BD'+v[1] for k,v in BGD.items()}); nui.update({k:'NP' for k in S if k[0]=='NP'})
    show(mk(S,'IN',org,nui),'WEST BENGAL',cty('USA','Middlesex/NewJersey;Hudson/NewJersey;Somerset/NewJersey;Mercer/NewJersey;Morris/NewJersey;Queens/NewYork;SantaClara/California;Alameda/California;SanMateo/California;ContraCosta/California;King/Washington;Middlesex/Massachusetts;Collin/Texas;Travis/Texas;Harris/Texas;Cook/Illinois;DuPage/Illinois;Fulton/Georgia;Forsyth/Georgia;Loudoun/Virginia;Fairfax/Virginia;Wake/NorthCarolina;LosAngeles/California;SanDiego/California;Allegheny/Pennsylvania;Franklin/Ohio;Maricopa/Arizona'.split(';')),60)
    for t,a,b in(('NJ/Bay raw',[k for _,k in cty('USA',['Middlesex/NewJersey','Hudson/NewJersey','Somerset/NewJersey','Mercer/NewJersey'])],[k for _,k in cty('USA',['SantaClara/California','Alameda/California','SanMateo/California'])]),):
        f=lambda ks:np.array([sum(S[k].get(d,0) for k in ks) for d in org]); x,y=f(a),f(b); x,y=x/x.sum(),y/y.sum(); print({IN[d][0]:round(p/q,2) for d,p,q in zip(org,x,y)})
