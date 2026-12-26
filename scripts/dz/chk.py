import json,csv,numpy as np
from collections import defaultdict
N={'479':'K','1561':'B','1843':'EK','1768':'EA'}; T=defaultdict(lambda:defaultdict(int))
for r in csv.DictReader(open('n/k_CD.csv')):
    if r['OBS_VALUE'] and r['CHARACTERISTIC'] in N: T[r['REF_AREA'][-4:]][N[r['CHARACTERISTIC']]]=int(float(r['OBS_VALUE']))
import re
t=open('../ca2/g.xml',encoding='utf8').read()
z=json.load(open('z_DZ.json')); q={k:v for k,v in z.items() if k.startswith('CA')}
print(sorted([(v[2],v[0],k) for k,v in q.items()],reverse=True)[:25])
