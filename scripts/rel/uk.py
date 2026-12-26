import json,glob
from collections import defaultdict
def T(f):
    d=json.load(open(f)); 
    for o in d.get('observations') or []:
        x=o['dimensions']; yield x[0]['option'],[y['option'] for y in x[1:]],o['observation']
for f in ['u_lerc.json']+sorted(glob.glob('v_*26a.json')):
    try: R=defaultdict(lambda:defaultdict(dict))
    except: pass
    n=0
    for a,k,v in T(f):
        n+=1
        if any('Bengali' in x for x in k) and v:
            e=[x for x in k if 'Asian British' in x or 'White' in x or 'Black' in x or 'Mixed' in x or 'Other ethnic' in x or 'not apply' in x]; r=k[-1]; R[a][e[0]][r]=v
    print(f,n)
    for a in sorted(R,key=lambda a:-sum(sum(x.values()) for x in R[a].values()))[:12]:
        for e in R[a]:
            t=sum(R[a][e].values())
            if t>=100 and (e.endswith('Indian') or f.startswith('u_')): print('  ',a,'|',e,t,R[a][e])
def two(f,A,C,area=None):
    D=defaultdict(lambda:defaultdict(int))
    for a,k,v in T(f):
        if any(A in x for x in k): 
            o=[x for x in k if A not in x]; D[a][o[0]]+=v
    return D
lr=two('u_lr.json','Bengali','r'); lc=two('u_lc.json','Bengali','c'); le=two('u_le.json','Bengali','e')
S=[]
for a in lr:
    r=lr[a]; c=lc[a]; e=le[a]; I=sum(v for k,v in c.items() if k.endswith('Southern Asia: India')); Bd=sum(v for k,v in c.items() if 'Bangladesh' in k); EI=sum(v for k,v in e.items() if k.endswith(': Indian'))
    S.append((I,a,sum(r.values()),Bd,EI,r.get('Hindu',0),r.get('Muslim',0),r.get('No religion',0),r.get('Not answered',0),r.get('Christian',0)))
S.sort(reverse=True); json.dump(S,open('S.json','w')); print('England+Wales',[sum(s[i] for s in S) for i in(0,2,3,4,5,6,7,8,9)])
print('India-born, area, Bengali speakers, Bangladesh-born, Indian ethnic, Hindu, Muslim, none, NA, Chr')
for s in S[:32]: print(s)
