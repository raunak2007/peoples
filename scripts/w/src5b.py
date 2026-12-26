from q import *
from concurrent.futures import ThreadPoolExecutor
import re
OWN=re.compile(r'own|taxpayer|billname|bill_name|name1|grantee|buyer',re.I)
def a_(q): return q,[(r['title'][:45],r['owner'][:20],r['url']) for r in get('https://www.arcgis.com/sharing/rest/search',{'q':q+' type:"Feature Service"','num':8,'f':'json'},25).get('results',[]) if r.get('url')]
def svc(u):
    r=get(u,{'f':'json'},20); return u,[s['name'] for s in r.get('services',[]) if re.search('parcel|assess|tax|cadas|propert',s['name'],re.I)],r.get('folders',str(r)[:100])
def lay(u):
    r=get(u+'/layers',{'f':'json'},25); return u,[(l['id'],l['name'],[f['name'] for f in (l.get('fields') or []) if OWN.search(f['name'])]) for l in r.get('layers',[])+r.get('tables',[]) if any(OWN.search(f['name']) for f in (l.get('fields') or []))] or str(r)[:120]
