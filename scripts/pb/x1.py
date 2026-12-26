import sys,io,contextlib
w=sys.argv[1]
src=open('r_bk.py').read().split("if w=='bd':")[0]; exec(src)
UKB='Tower Hamlets;Newham;Camden;Westminster;Redbridge;Enfield;Barking and Dagenham;Hackney;Southwark;Croydon;Luton;Birmingham;Sandwell;Walsall;Coventry;Oldham;Rochdale;Tameside;Hyndburn;Bradford;Leeds;Burnley;Cardiff;Swansea;Portsmouth;Newcastle upon Tyne;Sunderland;Middlesbrough;Bedford;Northampton;West Northamptonshire;St Albans;Manchester;Leicester;Swindon;Glasgow City;Aberdeen City'
UKP='Bradford;Birmingham;Manchester;Kirklees;Leeds;Luton;Slough;Glasgow City;Redbridge;Newham;Waltham Forest;Rochdale;Oldham;Pendle;Blackburn with Darwen;Bolton;Sheffield;Nottingham;Peterborough;Buckinghamshire;Derby;Hounslow;Ealing;Croydon;Cardiff;Bury;City of Edinburgh;Calderdale;Stoke-on-Trent;Rotherham;Walsall;Sandwell;Dudley;Hillingdon;Merton;Barking and Dagenham;Reading;Crawley;Watford;Wycombe;Newcastle upon Tyne;Middlesbrough;Burnley;Hyndburn;Preston;Oxford;High Peak;Coventry;Leicester;Trafford'
CA='Toronto;Peel;York/Ontario;Durham;Halton;Hamilton;Waterloo;Ottawa;Middlesex/Ontario;Essex;Montréal;Montreal;GreaterVancouver;DivisionNo.6/Alberta;DivisionNo.11/Alberta;DivisionNo.11/Manitoba;DivisionNo.11/Saskatchewan;DivisionNo.6/Saskatchewan;Halifax'.split(';')
PR={'AJK':'AzadKashmir','Potohar':'Rawalpindi Islamabad','Gujranwala div':'Gujranwala','Lahore':'Lahore','Faisalabad-Sargodha':'Faisalabad Sargodha','South Punjab':'Multan Bahawalpur DeraGhaziKhan','Karachi/Sindh':'Karachi Hyderabad Sukkur Larkana MirpurKhas RannofKutch','KP/Hazara':'Bannu DeraIsmailKhan F.A.T.A. Hazara Kohat Malakand Mardan Peshawar'}
if w=='bduk':
    S=load('bd_gb.csv'); g={x['properties']['shapeID']:x['properties']['shapeName'] for x in json.load(open('gb_BGD.json'))['features']}; o={k:lab(n.replace(' ',''),BR,'Rest (north/west)') for k,n in g.items()}
    show(mk(S,'BD',o,{('IN',k):v[1] for k,v in GST.items()}),'BD UK',uk(UKB),30)
if w=='bdca':
    S=load('bd_gadm.csv'); show(mk(S,'BD',{k:lab(v[0],BR,'Rest (north/west)') for k,v in BGD.items()},{('IN',k):v[1] for k,v in IN.items()}),'BD CA',cty('CAN',CA),30)
if w=='pkuk':
    G_=load('pk_gb.csv'); P=json.load(open('gb_PAK.json'))['features']; g={x['properties']['shapeID']:x['properties']['shapeName'] for x in P}; print(len(g),sorted(g.values()))
if w=='pkca':
    S=load('pk_gadm.csv'); N={a.replace('Z06.1.1','PAK.1.1').replace('Z06.6.1','PAK.6.1'):b for a,b,_,_ in gz('pak2.zip')}
    org={k[1]:lab(N[k[1]],PR,'Other') for k in S if k[0]=='PK'}; org={k:v for k,v in org.items() if v!='Other'}; M.lam=.3
    m=M(S,'PK',org,{k:'o' for k in N if k not in org}); show(m,'PK CA',cty('CAN',CA),40)
