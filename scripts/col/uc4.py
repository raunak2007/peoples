src=open('uc.py').read().split("if __name__")[0]; import json
Y={}
def mk(y): ns={}; exec(src.replace("('2023',)","('%s',)"%y),ns); return ns['g']
C=['Berkeley','Davis','Irvine','Los Angeles','Merced','Riverside','San Diego','Santa Barbara','Santa Cruz']; from concurrent.futures import ThreadPoolExecutor
j=[(c,y) for c in C for y in('2023','2025')]
with ThreadPoolExecutor(6) as ex:
    for (c,y),r in zip(j,ex.map(lambda t:mk(t[1])({'Campus':t[0],'STUDENT_LEVEL':'Undergraduate'}),j)): print(c,y,{k[1]:v for k,v in r.items() if k[1] in('Chinese','Taiwanese','Asian Indian','Korean','Vietnamese','Filipino','Japanese')})
