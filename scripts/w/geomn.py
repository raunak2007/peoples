import json,math
src=open('geony.py').read(); exec(src[:src.index("cn=cKDTree(grid)")])
import mnc as M
cn=cKDTree(grid).query(np.c_[M.X,M.Y])[1]
for z,n in((0,'CD3'),(1,'Manhattan within 5 km'),(2,'Brooklyn/Queens near')): k=M.zn==z; print(n,np.average(s[cn[k]],axis=0,weights=M.W[k]).round(3))
# whole borough at tract centres
p=[]
for r in csv.DictReader(open('../dl2/nyt.txt'),delimiter='|'):
    g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
    if g[:5]=='36061' and g in F.G and w>0: p.append((*F.G[g][:2],w,F.PU[g]==4103))
p=np.array(p,float); c2=cKDTree(grid).query(p[:,:2])[1]
for n,k in(('CD3',p[:,3]==1),('rest',p[:,3]==0)): print(n,'tract centres',np.average(s[c2[k]],axis=0,weights=p[k,2]).round(3))
