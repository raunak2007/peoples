import sys
w=sys.argv[1]; L=float(sys.argv[2]); part=int(sys.argv[3])
src=open('x3.py').read().split("if w in('pkuk'")[0].replace("w=sys.argv[1]; exec(src.replace(\"w=sys.argv[1]\\n\",\"\",1))","exec(src.replace(\"w=sys.argv[1]\\n\",\"\",1))")
exec(src)
mp=json.load(open('../us3/map.json')); D=defaultdict(list)
for sid,(k,gid,n,st) in mp.items(): D[k].append((sid,gid,n,st))
if part==0: print('dups',[(k,v) for k,v in D.items() if len(v)>1][:12])
pop={l.split('|')[0][9:]:[float(x or 0) for x in l.strip().split('|')[1:5]] for l in open('../us3/pop.txt') if l.startswith('0500')}
for a,b,n in(('09003','09110','Hartford'),('09001','09120','Fairfield'),('09009','09170','New Haven')): pop[a]=pop[b]
c=0 if w=='bd' else 1; T=900 if w=='bd' else 1400
ks=sorted([k for k in D if pop.get(k,[0,0])[c]>=T],key=lambda k:-pop[k][c])
if w=='pk':
    S=load('pk_gb.csv'); g={x['properties']['shapeID']:x['properties']['shapeName'] for x in json.load(open('gb_PAKold.json'))['features']}; org={k:kp(n) for k,n in g.items()}; org={k:v for k,v in org.items() if v!='Other'}; M.lam=L
    m=M(S,'PK',org,{k:'o' for k in g if k not in org}); key=lambda v:('US',v[0])
else:
    S=load('bd_gadm.csv'); M.lam=L; m=mk(S,'BD',{k:lab(v[0],BR,'Rest (north/west)') for k,v in BGD.items()},{('IN',k):v[1] for k,v in IN.items()}); key=lambda v:('US',v[1])
if part==0: print(m.R,'recovery',m.test(40))
out={}
for k in ks[part::3]:
    v=D[k][0]
    if key(v) not in S: print('no ties',k,v); continue
    a,b,q=m.est(key(v),16); out[k]=[v[2],v[3],pop[k][c],pop[k][c+2],a,list(b),list((q[1]-q[0])/2)]
json.dump([m.R,out],open(f'../us3/o_{w}_{L}_{part}.json','w')); print(w,L,part,len(out))
