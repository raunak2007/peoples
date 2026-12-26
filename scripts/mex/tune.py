import sys,re
fn,lam=sys.argv[1],float(sys.argv[2]); s=open('fx.py').read().replace('agg.json',fn).split("if __name__")[0]
s=s.replace("range(40)","range(15)").replace("print('lam',lam,'corr","g=min(np.arange(1,3.6,.1),key=lambda g:0); print('"+fn+"',lam,'slope %.2f'%((X@Y)/(Y@Y)),'corr")
s=re.sub(r"PL='.*?'\.split","PL='LosAngeles/California;SanDiego/California;Fresno/California;Cook/Illinois;Queens/NewYork;Dallas/Texas;Harris/Texas'.split",s)
exec(s); E=run(lam,False); print('   ',[(a[:3],b[:5],v,p) for a,b,v,p in E])
