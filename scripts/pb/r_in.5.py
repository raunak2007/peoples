import sys; from reg import *; M.lam=.5
S=load('gj_gadm.csv'); B=load('gj_gb.csv')
inv={k:v for k,v in IN.items()}
for q in(): print(IN[q][0],[IN[f][0] for f,_ in sorted(((k[1],v.get(q,0)) for k,v in S.items() if k[0]=='IN' and k[1]!=q),key=lambda x:-x[1])[:4]])
def mk(S,ids,st,R): 
    org={k:lab(v[0],R,'Rest of Telangana' if v[1]=='Telangana' and 'Hyderabad' in R else None) for k,v in ids.items() if v[1].replace(' ','') in st}; assert None not in org.values(),[ids[k] for k in org if org[k] is None]
    return M(S,'IN',org,{k:v[1] for k,v in ids.items()})
GB=gbn('GBR'); CA=cty('CAN',['Peel','Toronto','York/Ontario','GreaterVancouver','DivisionNo.6/Alberta','DivisionNo.11/Alberta','Waterloo','Ottawa/Ontario','Halton']); AU=cty('AUS',['Blacktown','Parramatta','Wyndham','Casey','TheHills','TheHillsShire']); NZ=[(n,('NZ',a)) for a,n,_,_ in gz('g41_NZL.zip') if n in('Auckland','Hamilton','Wellington')]
UKG=[(n,('GB',GB.get(n))) for n in 'Leicester;Harrow;Brent;Barnet;Hillingdon;Redbridge;Newham;Croydon;Ealing;Hounslow;Luton;Coventry;Birmingham;Blackburn with Darwen;Bolton;Preston;Kirklees;Crawley;Slough;Wandsworth;Manchester;Bradford;Cardiff'.split(';')]
if sys.argv[1]=='g':
    show(mk(S,IN,['Gujarat'],GJ),'GUJARAT',cty('USA',US)+CA+AU+NZ+[('Nairobi*',next(k for k in S if k[0]=='KE' and k[1].startswith('KEN.30')))]); show(mk(B,GST,['Gujarat'],GJ),'GUJARAT UK',UKG)
else:
    show(mk(S,IN,['AndhraPradesh','Telangana'],TL),'TELUGU',cty('USA',US+['Maricopa/Arizona','Hartford/Connecticut','SanJoaquin/California','Delaware/Ohio','Franklin/Ohio','Johnson/Kansas','Benton/Arkansas'])+CA+AU+NZ); show(mk(B,GST,['AndhraPradesh','Telangana'],TL),'TELUGU UK',UKG)
