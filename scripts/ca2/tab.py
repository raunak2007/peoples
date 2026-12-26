import csv,re
from collections import defaultdict
N={'607':'Punj','597':'Guj','598':'Hindi','538':'Tel','537':'Tam','536':'Mal','602':'Mar','535':'Kan'}; O=['Punj','Guj','Hindi','Tel','Tam','Mal','Mar','Kan']
gn=dict(re.findall(r'<[a-z]*:?Code [^>]*?id="(2021A0005\d+)"[^>]*>.*?<[a-z]*:?Name xml:lang="en">([^<]*)<',open('g.xml',encoding='utf8').read(),re.S))
def rd(f):
    T=defaultdict(lambda:dict.fromkeys(O,0.))
    for r in csv.DictReader(open(f)):
        if r['CHARACTERISTIC'] in N and r['OBS_VALUE']: T[r['REF_AREA']][N[r['CHARACTERISTIC']]]=float(r['OBS_VALUE'])
    return T
def pr(k,v): t=sum(v.values()); print(f'{k:<30}{t:>8.0f} ',[f'{o} {100*v[o]/t:.0f}' for o in O])
S=rd('c_CSD.csv'); tot=dict.fromkeys(O,0.)
for v in S.values():
    for o in O: tot[o]+=v[o]
print('CSD'); pr('CANADA',tot)
for k in sorted(S,key=lambda k:-sum(S[k].values()))[:42]: pr(gn.get(k,k),S[k])
F=rd('c_FSA.csv'); GR={'Scarborough':'M1','Rexdale/N Etobicoke':'M9V M9W','North York E(Don Mills/Thorncliffe)':'M3C M4H M3A','NYork Willowdale':'M2','Downtown Toronto':'M5 M4Y M4X M4W','Brampton NE':'L6P L6R L6S L6T','Brampton W':'L6X L7A L6Y','Brampton C':'L6V L6W L6Z','Malton':'L4T','Miss. City Centre':'L5B L4Z L5A L5R','Miss. NW':'L5M L5N L5W L5V','Surrey N/Newton':'V3W V3X V3V','Surrey S':'V3S V4A V4P V3Z','Surrey Whalley/Guildford':'V3T V3R','Calgary NE':'T3J T3N T1Y T2A','Calgary rest':'T2 T3','Edmonton SE Mill Woods':'T6K T6L T6T T6X','Edmonton SW':'T6W T6R T6V'}
print('FSA')
for g,p in GR.items():
    v=dict.fromkeys(O,0.); 
    for k,x in F.items():
        c=k[-3:]
        if any(c.startswith(q) for q in p.split()) and not(g=='Calgary rest' and c in('T3J','T3N','T2A')): 
            for o in O: v[o]+=x[o]
    pr(g,v)
r=list(csv.reader(open('ts/census2021-ts024-ltla.csv'))); I=dict(Punj=61,Guj=64,Hindi=60,Tel=66,Tam=67,Mal=68,Mar=65); I['Kan']=None
U={x[1]:{o:(float(x[I[o]]) if I[o] else 0.) for o in O} for x in r[1:]}; print('E&W (no Kannada; Punjabi incl Pakistan)'); t={o:sum(v[o] for v in U.values()) for o in O}; pr('E&W',t)
for k in sorted(U,key=lambda k:-sum(U[k].values()))[:34]: pr(k,U[k])
for l in('Hindi','Tel','Mal'): print(l,[(k,int(U[k][l]),f'{100*U[k][l]/sum(U[k].values()):.0f}%') for k in sorted(U,key=lambda k:-U[k][l])[:7]])
