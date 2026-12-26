from q import *
from concurrent.futures import ThreadPoolExecutor
import re
from collections import Counter
U='https://data.sf.gov/resource/g8m3-pdis.json'; S='ZHENG ZHANG LIN CHEN WANG LIU HUANG LI XU ZHU SHEN GU QIAN YAO ZHAO SUN GUO GAO'.split()
OT=set('CHAN WONG LEE LAM LEUNG CHEUNG HO NG YU WU YANG MA CHENG CHOW KWOK HUI TAM LAU YEE CHU FONG LOUIE MEI KUANG ZHOU LIANG TAN HE FENG DENG ZENG YE LUO CAI RUAN SITU TANG MAI GUAN WEN HU JIANG XIE LIAO YUEN'.split())
bad=re.compile(r'\b(INC|LLC|CORP|CO|LP|LLP|LTD|TRUST|GROUP|COMPANY|FAMILY|PARTNERS|ASSOCIATES|SERVICES?|PROPERTIES|ESTATE|DDS|RESTAURANT|FOUNDATION|ASSN|ASSOCIATION|BENEVOLENT)\b|&|/')
def f(s):
    return s,get(U,{'$select':'ownership_name,business_zip,max(coalesce(dba_end_date,"2027-01-01T00:00:00")) as e','$where':f"(upper(ownership_name) like '{s} %' or upper(ownership_name) like '% {s}')",'$group':'ownership_name,business_zip','$limit':20000},60)
D={};n=Counter()
with ThreadPoolExecutor(6) as e:
    for s,r in e.map(f,S):
        if isinstance(r,dict): print('ERR',s,r); continue
        for x in r:
            o=x['ownership_name'].upper().replace(',',' '); z=(x.get('business_zip') or '')[:5]; t=[a for a in o.split() if len(a)>1]
            if bad.search(o) or len(t)<2 or not z.startswith('941'): continue
            a,b=t[0] in S,t[-1] in S
            if a and (b or t[-1] in OT): n['ambiguous']+=1; continue
            if b and t[0] in OT: n['ambiguous']+=1; continue
            n['first' if a else 'last']+=1; D.setdefault(z,Counter())[s]+=1
json.dump(D,open('sfn.json','w')); print(n,{z:sum(v.values()) for z,v in sorted(D.items())})
