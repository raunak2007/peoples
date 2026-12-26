import io,contextlib
s=open('fin.py').read()
with contextlib.redirect_stdout(io.StringIO()): exec(s)
r=np.random.default_rng(0); n=20000; nat=r.triangular(.12,.20,.30,n); bc=r.triangular(.20,.30,.40,n)
def go(k):
    d,p,N,i,e=row(k); se=e/1.28; w=t2/(t2+se**2); m=mu+(i-mu)*w; sd=(w*se*se)**.5
    b=(d[1]*dbs+p[1]*pbs)/N; f=lambda x:np.clip(x*b/100,.05,.95); o=lambda q:q/(1-q)
    g=lambda x,q:(lambda z:z/(1+z))(o(q)*o(f(x))/o(b))
    R=g(m,.20); M=g(r.normal(m,sd,n),nat); q=np.percentile(M,[10,90]); B=(1-R)*.30/.80; bq=np.percentile((1-M)*bc/(1-nat),[10,90])
    fx=g(r.normal(m,sd,n),.20); fq=np.percentile(fx,[10,90])
    print(f"{nm(k):<20} shr {m:.0f} Reddy {100*R:.0f} ({100*q[0]:.0f}-{100*q[1]:.0f}) [rel only {100*fq[0]:.0f}-{100*fq[1]:.0f}] otherfwd {100*(1-R-B):.0f} bc/sc/st {100*B:.0f} ({100*bq[0]:.0f}-{100*bq[1]:.0f})")
for S in(['TPA','BOS','HOU','PHL','DFW','ATL','NNJ','AUS','SEA','RDU','PGH','CHI','DET','BAYs','DC','STL'],['06037','06073','06059','48085','48121','34023','06085','06001']):
    for k in S: go(k)
    print()
print('floor',10901*(1956+751+1583)/1956/ (472646*.93))
