import csv
b=dict(l.strip().split('|') for l in open('b01.dat')); T=[]
for x in csv.DictReader(open('b18.dat'),delimiter='|'):
    if x['GEO_ID'].startswith('1400000US') and int(b[x['GEO_ID']])>0: T.append((x['GEO_ID'][9:14],int(x['B02018_E002']),int(x['B02018_E008']),int(x['B02018_E021']),int(b[x['GEO_ID']])))
for lab,f in(('US',lambda t:1),('CA',lambda t:t[0][:2]=='06'),('no CA',lambda t:t[0][:2]!='06')):
    for a,b2 in((0,1),(1,5),(5,20),(20,50),(50,101)):
        q=[t for t in T if f(t) and a<=100*t[3]/t[4]<b2]; c=sum(t[1] for t in q); w=sum(t[2] for t in q); C=sum(t[1] for t in T if f(t)); Wt=sum(t[2] for t in T if f(t)); print(lab,f'{a}-{b2}% Indian tracts={len(q)} Chinese {c} ({100*c/C:.1f}%) Taiwanese {w} ({100*w/Wt:.1f}%) pop share Chinese {100*c/sum(t[4] for t in q):.1f}%')
