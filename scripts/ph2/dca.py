import sys,subprocess,json,re
from collections import Counter
S='oss6hf8jys2bmgxqd2gdz7w4oepm2il9'; f,name=sys.argv[1:3]
u=f'https://dca.box.com/index.php?rm=box_download_shared_file&shared_name={S}&file_id={f}'
p=subprocess.Popen(['curl','-sL','-m','115','-A','Mozilla/5.0',u],stdout=subprocess.PIPE); h=p.stdout.readline().decode('latin1').rstrip('\r\n'); print(name,h[:400],flush=True); 
sep='\t' if '\t' in h else ','; H=[x.strip('" ').lower() for x in h.split(sep)]
g=lambda *k:next((i for i,x in enumerate(H) if all(a in x for a in k)),None)
l=g('last'); l=g('name') if l is None else l; z=g('zip'); print(l,z)
C=Counter(); n=0
for r in p.stdout:
    v=r.decode('latin1').rstrip('\r\n').split(sep); n+=1
    if len(v)<=max(l,z): continue
    zz=v[z].strip('" ')[:5]
    if zz[:1]=='9': C[(re.sub('[^A-Z Ñ]','',v[l].upper()).strip(),zz)]+=1
    if n==1: print([x if i not in(l,) else '' for i,x in enumerate(v)][:4])
json.dump([[a,b,c] for (a,b),c in C.items()],open(f'd_{name}.json','w')); print(name,'rows',n,'kept',sum(C.values()),flush=True)
