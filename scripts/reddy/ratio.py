import json
from collections import Counter
n=json.load(open('npi.json')); c=Counter()
for q,h,z,s,g,y in n: c[(q, 'surname=REDDY' if q=='R' and g else '')]+=1
print(c)
