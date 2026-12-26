import json,re
p='scripts/make_regional_subgroups.py'; t=open(p,encoding='utf-8').read(); a=t.index('    "36081": [('); b=t.index('\n}\n',a); blk=t[a:b]
L=json.load(open('./w/pol.json')); it=iter(L)
new,n=re.subn(r'(-\d+\.\d+), (\d+\.\d+), ([\d.]+)\)',lambda m:(lambda l:f'{l[1]:.3f}, {l[2]:.3f}, {l[3]})')(next(it)),blk)
assert n==len(L)==19,(n,len(L)); new=new.replace('"East New York"','"Cypress Hills"'); open(p,'w',encoding='utf-8').write(t[:a]+new+t[b:]); print(new)
