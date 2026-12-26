exec(open("oc.py").read().split("\nif __name__")[0])
P3=(5912,5913,5916); c0=co('06059'); a=cant(pu(*P3)); b=cant(c0[~c0.P.isin([600000+p for p in P3])]); print('Little Saigon %.3f±%.3f n=%d'%a,'rest %.3f±%.3f n=%d'%b)
A={};G={}
for l in open('../dl2/tr.zip'):
    t=[x.strip() for x in l.split('\t')]
    if t[0]=='CA': G[t[1]]=(float(t[-1]),float(t[-2])); A[t[1]]=float(t[2])
KY=110.57; KX=111.32*np.cos(np.radians(33.76)); U=[(0,0)]+[(r*np.cos(t),r*np.sin(t)) for r,n in((.5,6),(.87,12)) for t in np.arange(n)*2*np.pi/n]
T=[]
for f in('la','lan'):
    for r in csv.DictReader(open(f'../dl2/{f}.txt'),delimiter='|'):
        g=r['GEO_ID'][-11:]; w=int(r['B05006_E049'] or 0)-int(r['B05006_E052'] or 0)
        if g not in G or w<=0: continue
        z=0 if tp.get(g) in P3 and g[:5]=='06059' else 1 if g[:5]=='06059' else 9; R=min(np.sqrt(A[g]/np.pi)/1000,1.5)
        T+=[(G[g][0]*KX+R*u,G[g][1]*KY+R*v,w/19,z) for u,v in U]
X,Y,W,zn=np.array(T).T; m0=W[zn==0].sum(); near=np.hypot(X+117.95*KX,Y-33.76*KY)<20; X,Y,W,zn=X[near|(zn==0)],Y[near|(zn==0)],W[near|(zn==0)],zn[near|(zn==0)]
res=[]
for lo in np.arange(-118.02,-117.88,.004):
    for la in np.arange(33.71,33.81,.004):
        D=np.hypot(X-lo*KX,Y-la*KY); 
        for r in np.arange(2.5,9,.25): I=D<=r; h=W[I&(zn==0)].sum(); w=W[I&(zn!=0)].sum(); res.append((h-w,h,w,W[I&(zn==9)].sum(),round(lo,3),round(la,3),r))
res.sort(reverse=True); print('area immigrants %.0f'%m0)
for x in res[:3]+[max((x for x in res if x[1]>=k*m0),key=lambda x:x[0]) for k in(.8,.85,.9)]: print('own %.2f other in circle %.0f (outside OC %.0f)'%(x[1]/m0,x[2],x[3]),[float(v) for v in x[4:]])
