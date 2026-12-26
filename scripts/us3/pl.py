import zipfile
N={}
for f,p in(('g.zip','16'),('c.zip','06')):
    z=zipfile.ZipFile(f)
    for l in z.read(z.namelist()[0]).decode('utf-8-sig').split('\n')[1:]:
        r=l.split('\t')
        if len(r)>3: N[p+r[1]]=(r[3],r[0])
P=[]
for l in open('pop.txt'):
    a=l.strip().split('|')
    if a[0][:2] in('16','06') and a[0][0:3] in('160','060'): 
        k=a[0][:2]+a[0].split('US')[1]
        if k in N: P.append((k[:2],N[k],float(a[1] or 0),float(a[3] or 0),float(a[2] or 0),float(a[4] or 0)))
for i,t in((2,'BD'),(4,'PK')):
    for p in('16','06'): print('\n',t,'place' if p=='16' else 'cousub',' | '.join(f'{x[1][0]} {x[1][1]} {x[i]:.0f}±{x[i+1]:.0f}' for x in sorted([x for x in P if x[0]==p],key=lambda x:-x[i])[:42]))
