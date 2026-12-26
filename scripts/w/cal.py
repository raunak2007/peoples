exec(open('base.py').read())
x=d[d.LANP.isin([1970,2000,2050])]
def f(n,s):
    w=s.PWGTP; T=w.sum(); print(n.ljust(30),int(T),'named %.3f'%(w[s.LANP!=1970].sum()/T),'cant share %.2f'%(w[s.LANP==2050].sum()/w[s.LANP!=1970].sum()),'| by birthplace named: '+' '.join('%s %.2f(%.0f%%)'%(k,w[(s.POBP==b)&(s.LANP!=1970)].sum()/max(w[s.POBP==b].sum(),1),100*w[s.POBP==b].sum()/T) for k,b in(('PRC',207),('HK',209),('TW',240),('VN',247)))+' US %.2f'%(w[(s.POBP<100)&(s.LANP!=1970)].sum()/w[s.POBP<100].sum()))
for n,c in (('US',None),('San Francisco','06075'),('Alameda','06001'),('Sacramento','06067'),('Los Angeles','06037'),('San Mateo','06081'),('Santa Clara','06085'),('King WA','53033'),('Honolulu','15003'),('Cook','17031'),('Norfolk MA','25021'),('Suffolk MA','25025'),('Philadelphia','42101'),('Manhattan','36061'),('Queens','36081'),('Brooklyn','36047'),('Staten','36085')): f(n,x if c is None else x[x.c==c])
f('Bensonhurst',x[x.P==3604311]); f('Sheepshead',x[x.P==3604315]); f('Daly City',x[x.P.isin([608101,608102])]); f('Sunset Park',x[x.P==3604307]); f('Flushing',x[x.P==3604407])
