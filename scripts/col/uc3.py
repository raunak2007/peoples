exec(open('uc.py').read().split("if __name__")[0])
import json
C={'Berkeley':'Berkeley','Davis':'Davis','Irvine':'Irvine','Los Angeles':'Los Angeles','Merced':'Merced','Riverside':'Riverside','San Diego':'San Diego','Santa Barbara':'Santa Barbara','Santa Cruz':'Santa Cruz'}
T=[{'Campus':'Berkeley','STUDENT_LEVEL':'Undergraduate',n:'International'} for n in('RESIDENCY_STATUS','RESIDENCE','RESIDENCY_TYPE','Residency status','STUDENT_RESIDENCY','RES_STATUS','CITIZENSHIP','Residency ')]
with ThreadPoolExecutor(8) as ex:
    b=ex.map(g,[{'Campus':c,'STUDENT_LEVEL':'Undergraduate'} for c in C]); a=ex.map(g,T); out={}
    for c,r in zip(C,b): out[c]={k[1]:int(v.replace(',','') or 0) for k,v in r.items() if k[0]=='Asian'}
    for t,r in zip(T,a): print(list(t)[2],r.get(('Asian','Chinese','A')) if isinstance(r,dict) else repr(r[:30]))
json.dump(out,open('ucug.json','w'))
