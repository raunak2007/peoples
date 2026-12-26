exec(open('mp.py').read().split("\nprint('reference'")[0])
sb=co('42091','42017','42045','42029'); T,e,m,n=ad(sb); print('PA suburbs',T,n,'named %.2f±%.2f cant %.2f±%.2f'%(e[2],m[2],e[0],m[0]))
ph=co('42101'); 
def hk(x): # naming rate by birthplace
    s=sp(x); return {k:'%.2f n=%d'%(s[(s.POBP.isin(q))&(s.LANP!=1970)].PWGTP.sum()/s[s.POBP.isin(q)].PWGTP.sum(),s.POBP.isin(q).sum()) for k,q in(('PRC',[207]),('US',range(1,57)))}
print('Phila',hk(ph),'suburbs',hk(sb),'ref',hk(ref))
rt=e[2]; print('Phila corrected with suburban rate %.2f'%ad(ph,rt)[1][1],'with Brooklyn rate %.2f'%ad(ph)[1][1])
