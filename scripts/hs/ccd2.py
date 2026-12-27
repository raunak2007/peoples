import csv,sys,collections,json
T=collections.defaultdict(lambda:[0,0]); N={}; G={'Grade 9','Grade 10','Grade 11','Grade 12'}
r=csv.reader(sys.stdin); h=next(r); I={k.lstrip('\ufeffï»¿'):i for i,k in enumerate(h)}
g,t,re,c,s=[I[k] for k in('GRADE','TOTAL_INDICATOR','RACE_ETHNICITY','STUDENT_COUNT','NCESSCH')]
for x in r:
    if x[g] in G and x[t].startswith('Category Set A'):
        v=int(x[c]) if x[c].isdigit() else 0; q=T[x[s]]; q[0]+=v
        if x[re]=='Asian': q[1]+=v
        if x[s] not in N: N[x[s]]=(x[I['SCH_NAME']],x[I['ST']],x[I['LEAID']],x[I['ST_SCHID']])
json.dump({k:[*v,*N[k]] for k,v in T.items()},open('ccd.json','w')); print(len(T))
