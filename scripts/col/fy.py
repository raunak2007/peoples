import csv,io,re,sys,subprocess,json,urllib.request as R
from concurrent.futures import ThreadPoolExecutor
s=set(re.findall(r'/schools/([a-z0-9-]+)',open('schools.html').read()))
W='berkeley|ucla|uc-|california|stanford|cornell|penn$|upenn|pennsylvania$|brown|dartmouth|northwestern|vanderbilt|washu|washington-univ|university-of-washington|^uw|georgetown|tufts|nyu|new-york-univ|boston-univ|northeastern|caltech|rutgers|georgia|gatech|ut-austin|texas-at|houston|buffalo|binghamton|umd|maryland|virginia|vt$|case-west|uchicago|chicago|emory|san-jose|duke|rice|drexel|purdue|minnesota|wisconsin|ohio-state|penn-state|cal-poly|usc|williams|pomona|wellesley|swarth|amherst|notre|pitt|unc$|ut-dallas|cuny|baruch|hunter|queens|hawaii|illinois|barnard|santa-clara|rochester|rensselaer|johns|jhu|mit$|harvard|princeton|yale|columbia'
s=sorted(x for x in s if re.search(W,x))
def g(x):
    for y in('2026-27','2025-26'):
        try:
            q=R.Request(f'https://www.quadfile.org/schools/{x}/{y}/cds.csv',headers={'User-Agent':'Mozilla/5.0','X-Quadfile-Client':'research'})
            d={r['field_id']:r for r in csv.DictReader(io.StringIO(R.urlopen(q,timeout=25).read().decode('utf-8-sig')))}
            n=lambda k: float(d[k]['value'].replace(',',''))
            if 'Asian' in d['B.206']['field_label']: return x,y,d['B.206']['school_name'],n('B.206'),n('B.210'),n('B.201') if 'B.201' in d else None
        except Exception as e: err=repr(e)[:50]
    return x,None,err
with ThreadPoolExecutor(6) as e: L=list(e.map(g,s))
json.dump(L,open('fy.json','w'))
for r in sorted([r for r in L if r[1]],key=lambda r:-r[3]/r[4]): print(r[0],r[1],int(r[3]),int(r[4]),r[5],f'{100*r[3]/r[4]:.1f}%')
print('NONE',[(r[0],r[2]) for r in L if not r[1]])
