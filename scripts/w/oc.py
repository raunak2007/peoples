src=open('sm.py').read().split("if __name__")[0].replace('scp.json','ocp.json').replace('tb.txt','lan.txt'); exec(src)
if __name__=='__main__':
    for p in sorted(N): line(f'{p} '+N[p].split('--')[-1].replace(' PUMA',''),(p,))
    line('county',tuple(N)); print('csv county check', '%.3f±%.3f n=%d'%cant(co('06059')))
    Zp=json.load(open('drez.json')); print({k:sum(v.values()) for k,v in sorted(Zp.items()) if k[:3] in('926','927','928','906') and sum(v.values())>=8})
