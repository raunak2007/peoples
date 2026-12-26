import sys,subprocess,json,re,hashlib
from collections import Counter
f,name=sys.argv[1:3]; Z=re.compile('9(0[0-8]|1[0-8]|35|4[0-9]|5[01])')
p=subprocess.Popen(['curl','-sL','-m','115','-A','Mozilla/5.0',f'https://dca.box.com/index.php?rm=box_download_shared_file&shared_name=oss6hf8jys2bmgxqd2gdz7w4oepm2il9&file_id={f}'],stdout=subprocess.PIPE)
H=[x.strip('" ').lower() for x in p.stdout.readline().decode('latin1').rstrip('\r\n').split('\t')]
i=lambda k:H.index(k); l,fn,mn,z,st,io=i('org/last name'),i('first name'),i('middle name'),i('zip'),i('license status'),i('indiv/org')
S={};C=Counter();n=0
for r in p.stdout:
    n+=1; v=[x.strip('" ') for x in r.decode('latin1').rstrip('\r\n').split('\t')]
    if len(v)<=max(z,st) or not Z.match(v[z]): continue
    C[v[st]]+=1; k=lambda s:re.sub('[^A-Z]','',s.upper())
    S[hashlib.sha1((k(v[l])+'|'+k(v[fn])+'|'+v[z][:5]).encode()).hexdigest()[:16]]=[k(v[l].upper().replace('Ñ','N')),v[z][:5],v[st]]
json.dump(S,open(f'w_{name}.json','w')); print(name,n,len(S),C.most_common(6),flush=True)
