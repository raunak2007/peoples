import csv,sys,re,json
from collections import Counter
s=set(sys.argv[2].split()); seen=set(); 
for r in csv.reader(sys.stdin):
    if len(r)<22: continue
    ln=r[16].strip().upper(); fn=r[17].strip().upper()
    if not ln and r[15]:
        p=r[15].upper().split(','); ln=p[0].strip(); fn=p[1].strip() if len(p)>1 else ''
    w=ln.split(); ln=w[-1] if w else ''
    if ln in s: seen.add((ln,fn.split()[0] if fn else '',r[19].strip().upper(),r[20][:2].upper(),r[21][:3].upper()))
json.dump(sorted(seen),open(sys.argv[1],'w'))
