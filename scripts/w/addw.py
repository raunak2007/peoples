import json,sys
W='./w/'; Z=json.load(open(W+'maz.json')); w=json.load(open(W+'well.json')); k='Rest of Norfolk County'
old=(26,148,78,177,209,120,67,157); assert tuple(Z[k]['names'])==old
new=tuple(a+w[s] for a,s in zip(old,'ZHENG ZHANG LIN CHEN WANG LIU HUANG LI'.split()))
p='scripts/foochow_surnames.py'; t=open(p).read(); assert t.count(str(old))==1; t=t.replace(str(old),str(new))
a='   # Brookline, Milton, Dedham, Needham, Westwood\n'; assert t.count(a)==1; open(p,'w').write(t.replace(a,'   # Brookline, Milton, Dedham, Needham, Westwood, Wellesley\n'))
sys.path.insert(0,'scripts'); import foochow_surnames as f
Z[k]['names']=list(new); Z[k]['F']=f.foochow_share(new,Z[k]['C']); print(new,Z[k]['F'],f.fit(new)[1].round(3)); json.dump(Z,open(W+'maz.json','w'))
