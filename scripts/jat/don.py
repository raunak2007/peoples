import csv,sys,json
from cs import K,pb
seen=set()
for r in csv.reader(sys.stdin):
    if len(r)<22: continue
    ln=r[16].strip().upper(); fn=r[17].strip().upper(); mid=''
    if not ln and r[15]: p=r[15].upper().split(','); ln=p[0].strip(); fn=p[1].strip() if len(p)>1 else ''
    w=ln.split(); f=fn.split()
    if not w or not f: continue
    if w[-1] in K or w[-1] in('SINGH','KAUR') or 'SINGH' in f or 'KAUR' in f or pb(f[0]): seen.add((w[-1],f[0],r[19].strip().upper().replace('.',''),r[20][:2].upper(),r[21][:3].upper(),int('SINGH' in w+f or 'KAUR' in w+f)))
json.dump(sorted(seen),open(sys.argv[1],'w')); print(sys.argv[1],len(seen))
