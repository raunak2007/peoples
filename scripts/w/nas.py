from q import *
from concurrent.futures import ThreadPoolExecutor
S=['ZHENG','ZHANG','LIN','CHEN','WANG','LIU','HUANG','LI']
X117='11709 11710 11714 11732 11735 11753 11756 11758 11762 11765 11771 11783 11791 11793 11797'.split()
def ok(z): z=z[:5]; return (z[:3] in('110','115','118') and z not in('11004','11005')) or z in X117
def one(j):
    z,s=j; ids=set()
    for _ in range(3):
        r=get('https://npiregistry.cms.hhs.gov/api/',{'version':'2.1','last_name':s,'postal_code':z+'*','enumeration_type':'NPI-1','limit':200},15)
        if 'results' in r: break
    else: return s,None,0
    for x in r['results']:
        if x['basic'].get('last_name','').upper()==s and any(a['address_purpose']=='LOCATION' and ok(a['postal_code']) for a in x['addresses']): ids.add(x['number'])
    return s,ids,len(r['results'])>=200
with ThreadPoolExecutor(8) as e: R=list(e.map(one,[(z,s) for z in('110','115','118','117') for s in S]))
print('failed',sum(i is None for _,i,_ in R),'capped',sum(bool(c) for *_,c in R))
v=[len(set().union(*[i for t,i,_ in R if t==s])) for s in S]; print('NPI Nassau',v); json.dump(v,open('nas.json','w'))
