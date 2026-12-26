import re
src=open('sm.py').read().split("if __name__")[0].replace('scp.json','nyp.json').replace('tb.txt','nyt.txt'); exec(src)
pu=lambda *p:d[d.P.isin([3600000+q for q in p])]
if __name__=='__main__':
    for p in sorted(N):
        if p//100 in(43,44): line(f'{p} '+N[p].replace('NYC-','').replace(' PUMA','').replace('Community District','CD'),(p,)); x=pu(p); s=x[x.LANP.isin([1970,2000,2050])]; print('      min nan',x[x.LANP==2030].PWGTP.sum(),'only-Chinese %.2f'%(s[s.LANP==1970].PWGTP.sum()/max(s.PWGTP.sum(),1)))
