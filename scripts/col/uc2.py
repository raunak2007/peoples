exec(open('uc.py').read().split("if __name__")[0])
import json
N=['STUDENT_LEVEL','Student Level','Student level ','UG/GR','Level','STUDENT LEVEL','Student level (UG/GR)','UG_GR','Career','Parameters.Student level','LEVEL','STUD_LVL','Student Level Parameter','Residency','RESIDENCY','Pell recipient (UG only)','Undergraduate entry level','ENTRY_LEVEL','Enrollment status']
V={'RESIDENCY':'CA Resident','Residency':'CA Resident','Pell recipient (UG only)':'Yes','Undergraduate entry level':'Freshman','ENTRY_LEVEL':'Freshman','Enrollment status':'New'}
T=[{'Campus':'Berkeley',n:V.get(n,'Undergraduate')} for n in N]
C=['Berkeley','Davis','Irvine','Los Angeles','Merced','Riverside','San Diego','Santa Barbara','Santa Cruz']
with ThreadPoolExecutor(8) as ex:
    a=ex.map(g,T); b=ex.map(g,[{'Campus':c} for c in C])
    for t,r in zip(T,a): print(t, (r.get(('Asian','Chinese','A')) if isinstance(r,dict) else 'none:'+repr(r[:40])))
    out={}
    for c,r in zip(C,b):
        out[c]={k[1]:int(v.replace(',','')) for k,v in r.items() if k[0]=='Asian'} if isinstance(r,dict) else None; print(c,out[c])
json.dump(out,open('ucall.json','w'))
