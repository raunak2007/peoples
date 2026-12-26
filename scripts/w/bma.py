exec(open('mp.py').read().split("\nprint('reference'")[0])
N={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open('map.json'))['features']}
if __name__=='__main__':
    for p in sorted(N):
        x=d[d.P==2500000+p]; T=sp(x).PWGTP.sum()
        if T<800: continue
        T,e,m,k=ad(x); b=x[x.POBP.isin([207,209,240])]; w=b.PWGTP.sum(); print(x.c.iloc[0],p,N[p][:88],'|',T,k,'named %.2f raw %.2f±%.2f'%(e[2],e[0],m[0]),[round(100*b[b.POBP==q].PWGTP.sum()/w) for q in(207,209,240)])
