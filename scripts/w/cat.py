from q import *
from concurrent.futures import ThreadPoolExecutor
def c(a):
    dom,q=a; r=get('https://api.us.socrata.com/api/catalog/v1',{'domains':dom,'search_context':dom,'q':q,'limit':6},30); return a,[(x['resource']['id'],x['resource']['name'][:60],[f for f in x['resource']['columns_field_name'] if any(s in f for s in('name','zip','city','owner','county'))][:9]) for x in r.get('results',[])]
Q=[('data.sfgov.org','registered business locations'),('data.sfgov.org','building permits contacts owner'),('data.wa.gov','professional license name county'),('data.wa.gov','health care provider credential'),('data.wa.gov','contractor license principal'),('data.wa.gov','real estate licensee'),('data.wa.gov','cosmetology license'),('data.seattle.gov','business license owner'),('data.kingcounty.gov','property owner taxpayer name'),('data.bellevuewa.gov','business license')]
with ThreadPoolExecutor(5) as e:
    for a,r in e.map(c,Q):
        print(a); [print('   ',x) for x in r]
