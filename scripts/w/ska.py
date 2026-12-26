exec(open('mp.py').read().split("\nprint('reference'")[0])
def b(x): w=x[x.POBP.isin([207,209,240])]; T=max(w.PWGTP.sum(),1); return [round(100*w[w.POBP==q].PWGTP.sum()/T) for q in(207,209,240)]
if __name__=='__main__':
    print(ad(ref)[1:3]); d.P=d.P.astype(int)
    for st,m,rng in ((600000,'map06.json',range(7507,7515)),(5300000,'map53.json',range(23301,23319))):
        N={int(x['attributes']['PUMA']):x['attributes']['NAME'] for x in json.load(open(m))['features']}
        for p in rng:
            x=d[d.P==st+p]; T,e,mm,k=ad(x) if len(sp(x)) else (0,[0]*3,[0]*3,0); print(p,N[p].split('--')[-1][:62],T,k,'named %.2f cant %.2f±%.2f'%(e[2],e[0],mm[0]),b(x))
